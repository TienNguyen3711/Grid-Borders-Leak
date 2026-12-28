// SQ3 driver for the released AdaTrace code with its attack defences on (attacksON = true, Section 3.3 of the
// paper; PLAN.md section 4d). Identical to AdaTraceDriver except that the flag is true; built into
// external/AdaTrace/build_audit_attacks so the build of the other arms is not touched. A run that stops with the
// released code's KeyDuplicateException is written as an empty output marked '#stopped' (amendment, PLAN.md 4d).
// Usage: java AdaTraceDriverAttacks <input.dat> <epsilon> <nRuns> <outPrefix> [minX maxX minY maxY nOut]
// ("data data data data nOut" keeps the released border from the data and fixes the output size)
// Without the optional arguments it calls Main.Synthesize_Trajectories as released (grid border from the data,
// output size = input size, attacksON = true). With them it runs the same steps with a fixed public border and
// nOut output trajectories. AdaTrace draws from unseeded java.util.Random / commons-math generators, so runs are
// independent but not reproducible from a seed.
import java.io.File;
import java.io.OutputStream;
import java.io.PrintStream;
import java.util.List;

public class AdaTraceDriverAttacks {
    public static void main(String[] a) throws Exception {
        List<Trajectory> db = Main.readTrajectories(new File(a[0]));
        double eps = Double.parseDouble(a[1]);
        int runs = Integer.parseInt(a[2]);
        PrintStream out = System.out;
        System.setOut(new PrintStream(OutputStream.nullOutputStream()));
        for (int i = 0; i < runs; i++) {
          try {
            List<Trajectory> syn;
            if (a.length > 4) {
                double minX, maxX, minY, maxY;
                if (a[4].equals("data")) {  // border from the data, as Synthesize_Trajectories computes it
                    List<Double> b = Main.getDataBoundaries(db);
                    minX = b.get(0); maxX = b.get(1); minY = b.get(2); maxY = b.get(3);
                } else {
                    minX = Double.parseDouble(a[4]); maxX = Double.parseDouble(a[5]);
                    minY = Double.parseDouble(a[6]); maxY = Double.parseDouble(a[7]);
                }
                int nOut = Integer.parseInt(a[8]);
                // Same steps and hardcoded parameters as Main.Synthesize_Trajectories, border fixed.
                boolean interp = true;
                int cellCount = 6;
                double[] w = {0.05, 0.35, 0.50, 0.10};
                Grid grid = new Grid(cellCount, minX, maxX, minY, maxY);
                List<GridTrajectory> g = Main.convertTrajToGridTraj(db, grid, interp, w[0] * eps, (1.0 - w[0]) * eps);
                double[][] mk = Main.extractMarkovProbs(g, grid, w[1] * eps);
                TripDistribution td = new TripDistribution(g, grid, w[2] * eps);
                LengthDistribution ld = new LengthDistribution(g, grid, w[3] * eps);
                syn = Main.generateAttackResilientTrajectories(grid, mk, td, ld, nOut, true, g, db);
            } else {
                syn = Main.Synthesize_Trajectories(db, eps, true);
            }
            Main.writeToFile(syn, a[3] + i + ".dat");
          } catch (edu.wlu.cs.levy.CG.KeyDuplicateException e) {
            // The released outlier defence stops when two synthetic trips share a start (or end) point. The stop is
            // an output of the mechanism ("no release"): written as an empty output, never redrawn (PLAN.md 4d).
            java.nio.file.Files.writeString(java.nio.file.Path.of(a[3] + i + ".dat"), "#stopped KeyDuplicateException\n");
          }
        }
        System.setOut(out);
        System.out.println("done " + runs);
    }
}
