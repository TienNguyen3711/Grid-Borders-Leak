"""transformers runner for SQ1: per-token log-probabilities of a given text (optionally after a context) and greedy
continuation. All reported numbers come from this runner on pinned checkpoints (PLAN.md, decisions).
"""
from __future__ import annotations

from dataclasses import dataclass

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer


def best_device() -> str:
    if torch.cuda.is_available():
        return "cuda"
    return "mps" if torch.backends.mps.is_available() else "cpu"


@dataclass
class Runner:
    model_id: str
    revision: str | None = None
    dtype: torch.dtype = torch.bfloat16
    device: str | None = None

    def __post_init__(self):
        self.device = self.device or best_device()
        self.tok = AutoTokenizer.from_pretrained(self.model_id, revision=self.revision)
        self.model = AutoModelForCausalLM.from_pretrained(self.model_id, revision=self.revision,
                                                          dtype=self.dtype).to(self.device).eval()
        self.bos = [self.tok.bos_token_id] if self.tok.bos_token_id is not None else []

    def _ids(self, text: str) -> list[int]:
        return self.tok(text, add_special_tokens=False)["input_ids"]

    @torch.no_grad()
    def token_logprobs(self, text: str, context: str | None = None) -> list[float]:
        """Log-probability of every token of `text`; with `context`, the context tokens come first and are not scored.

        Context and text are tokenised separately and concatenated, so the scored tokens are exactly the text's own
        tokens with or without context (CoDeC compares the same tokens in both conditions).
        """
        ctx = self._ids(context) if context else []
        x = self._ids(text)
        n = len(self.bos) + len(ctx) + len(x)
        cfg = self.model.config  # multimodal checkpoints (Gemma 3) keep the limit in text_config
        limit = getattr(cfg, "max_position_embeddings", None) or getattr(getattr(cfg, "text_config", None),
                                                                         "max_position_embeddings", None)
        if limit and n > limit:
            raise ValueError(f"{n} tokens exceed the model's {limit} positions")
        ids = torch.tensor([self.bos + ctx + x], device=self.device)
        logits = self.model(ids).logits[0]  # [n, vocab] in the model dtype
        start = len(self.bos) + len(ctx) - 1  # position predicting the first token of text
        lo = max(start, 0)
        # Only the rows that predict text tokens go to float32 (same values as converting all rows, less memory:
        # Gemma 3's 262k vocabulary made the full float32 copy several GB and ran the MPS GPU out of memory).
        lp = torch.log_softmax(logits[lo:n - 1].float(), dim=-1)
        tok_lp = lp.gather(1, ids[0, lo + 1:n, None])[:, 0].tolist()
        del logits, lp
        self._free()
        # no BOS and no context: the first text token has no prediction
        return ([float("nan")] if start < 0 else []) + tok_lp

    @torch.no_grad()
    def token_stats(self, text: str) -> tuple[list[float], list[float], list[float]]:
        """Per token of `text` (no context): log p(token), and the mean and standard deviation of log p(z) for z drawn
        from the model's own next-token distribution (Min-K%++, Zhang et al.). The first list equals token_logprobs."""
        x = self._ids(text)
        ids = torch.tensor([self.bos + x], device=self.device)
        logits = self.model(ids).logits[0]
        lo, n = max(len(self.bos) - 1, 0), ids.shape[1]
        out = ([], [], [])
        for a in range(lo, n - 1, 128):  # in blocks: the float32 vocabulary matrix is the memory peak
            b = min(a + 128, n - 1)
            lp = torch.log_softmax(logits[a:b].float(), dim=-1)
            p = lp.exp()
            mu = (p * lp).sum(-1)
            sd = (p * (lp - mu[:, None]).square()).sum(-1).sqrt()  # not E[x^2] - mu^2: that cancels in float32
            for acc, v in zip(out, (lp.gather(1, ids[0, a + 1:b + 1, None])[:, 0], mu, sd)):
                acc.extend(v.tolist())
        del logits
        self._free()
        pad = [] if self.bos else [float("nan")]
        return tuple(pad + v for v in out)

    def _free(self) -> None:
        if self.device == "mps":
            torch.mps.empty_cache()
        elif self.device == "cuda":
            torch.cuda.empty_cache()

    @property
    def _pad(self) -> int:
        return self.tok.pad_token_id or self.tok.eos_token_id

    @torch.no_grad()
    def continue_line(self, prefix: str, max_new_tokens: int = 48, stop_at_newline: bool = True) -> str:
        """Greedy continuation of `prefix`, cut at the first newline.

        With stop_at_newline, generation stops once the newline is produced instead of running to max_new_tokens
        (added 2026-12-05 for runtime): one sequence, same steps, so the text up to the newline is the same. Batching
        several prompts was tried and dropped: it changed greedy digits in 10-12 of 30 completions (PLAN.md).
        """
        ids = torch.tensor([self.bos + self._ids(prefix)], device=self.device)
        stop = {"stop_strings": ["\n"], "tokenizer": self.tok} if stop_at_newline else {}
        out = self.model.generate(ids, attention_mask=torch.ones_like(ids), max_new_tokens=max_new_tokens,
                                  do_sample=False, pad_token_id=self._pad, **stop)
        text = self.tok.decode(out[0, ids.shape[1]:], skip_special_tokens=True)
        del out
        self._free()
        return text.split("\n", 1)[0]

    @torch.no_grad()
    def chat(self, prompt: str, max_new_tokens: int = 128, prefill: str = "") -> dict:
        """One user turn through the checkpoint's own chat template, greedy (SQ2 attacker). Qwen3's thinking mode is
        switched off with the template's enable_thinking flag (other templates ignore it). `prefill` starts the
        assistant's answer; the returned text includes it."""
        text = self.tok.apply_chat_template([{"role": "user", "content": prompt}], tokenize=False,
                                            add_generation_prompt=True, enable_thinking=False) + prefill
        ids = torch.tensor([self._ids(text)], device=self.device)  # the template already holds BOS where needed
        cfg = self.model.config
        limit = getattr(cfg, "max_position_embeddings", None) or getattr(getattr(cfg, "text_config", None),
                                                                         "max_position_embeddings", None)
        if limit and ids.shape[1] + max_new_tokens > limit:
            raise ValueError(f"{ids.shape[1]} prompt tokens + {max_new_tokens} exceed the model's {limit} positions")
        out = self.model.generate(ids, attention_mask=torch.ones_like(ids), max_new_tokens=max_new_tokens,
                                  do_sample=False, pad_token_id=self._pad)
        gen = out[0, ids.shape[1]:]
        reply = prefill + self.tok.decode(gen, skip_special_tokens=True)
        del out
        self._free()
        return {"text": reply, "prompt_tokens": int(ids.shape[1]), "completion_tokens": int(gen.shape[0])}

    @torch.no_grad()
    def chat_cot(self, prompt: str, reason_tokens: int, prefill: str = "", answer_tokens: int = 32) -> dict:
        """Chain-of-thought attacker for checkpoints without a thinking mode (PLAN.md 4b): greedy reasoning for at most
        reason_tokens tokens, then "Final answer: " + prefill and a greedy answer, as in chat()."""
        first = self.chat(prompt, reason_tokens)
        text = self.tok.apply_chat_template([{"role": "user", "content": prompt}], tokenize=False,
                                            add_generation_prompt=True, enable_thinking=False)
        ids = torch.tensor([self._ids(text + first["text"].rstrip() + "\n\nFinal answer: " + prefill)], device=self.device)
        out = self.model.generate(ids, attention_mask=torch.ones_like(ids), max_new_tokens=answer_tokens,
                                  do_sample=False, pad_token_id=self._pad)
        ans = out[0, ids.shape[1]:]
        reply = prefill + self.tok.decode(ans, skip_special_tokens=True)
        del out
        self._free()
        return {"text": reply, "thinking": first["text"], "think_tokens": first["completion_tokens"],
                "think_closed": first["completion_tokens"] < reason_tokens, "prompt_tokens": first["prompt_tokens"],
                "completion_tokens": first["completion_tokens"] + int(ans.shape[0])}

    @torch.no_grad()
    def chat_thinking(self, prompt: str, think_budget: int, seed: int, prefill: str = "", answer_tokens: int = 32,
                      sampling: dict | None = None) -> dict:
        """SQ2 reasoning attacker (Qwen3 thinking mode). Phase 1 samples the thinking block with the model card's
        thinking-mode settings (the card warns against greedy decoding there: repetition), seeded per query, for at
        most `think_budget` tokens, stopping at </think>. If the budget runs out, the block is closed by appending
        </think> (budget forcing). Phase 2 continues greedily after `prefill` for at most `answer_tokens` tokens.
        Returns the answer text (with prefill), the thinking text, its token count and whether it closed by itself."""
        sampling = sampling or {"temperature": 0.6, "top_p": 0.95, "top_k": 20}  # min_p 0 = off
        text = self.tok.apply_chat_template([{"role": "user", "content": prompt}], tokenize=False,
                                            add_generation_prompt=True, enable_thinking=True)
        ids = torch.tensor([self._ids(text)], device=self.device)
        torch.manual_seed(seed)
        out = self.model.generate(ids, attention_mask=torch.ones_like(ids), max_new_tokens=think_budget,
                                  do_sample=True, pad_token_id=self._pad, stop_strings=["</think>"],
                                  tokenizer=self.tok, **sampling)
        gen = out[0, ids.shape[1]:]
        think = self.tok.decode(gen, skip_special_tokens=False)
        del out
        self._free()
        closed = "</think>" in think
        think = think.split("</think>", 1)[0] + "</think>"
        cont = text + think + "\n\n" + prefill
        ids2 = torch.tensor([self._ids(cont)], device=self.device)
        out = self.model.generate(ids2, attention_mask=torch.ones_like(ids2), max_new_tokens=answer_tokens,
                                  do_sample=False, pad_token_id=self._pad)
        ans = out[0, ids2.shape[1]:]
        reply = prefill + self.tok.decode(ans, skip_special_tokens=True)
        del out
        self._free()
        return {"text": reply, "thinking": think, "think_tokens": int(gen.shape[0]), "think_closed": closed,
                "prompt_tokens": int(ids.shape[1]), "completion_tokens": int(gen.shape[0]) + int(ans.shape[0])}

