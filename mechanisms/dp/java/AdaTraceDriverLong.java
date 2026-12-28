// AdaTrace with a given border, for the DP-border arm (PLAN.md section 4b). Same steps as AdaTraceDriver with explicit bounds,
// except that the k-step Markov matrices are computed on demand. The released Main.generateSyntheticTrajs computes
// them up to k = 100 and throws IndexOutOfBoundsException when a synthetic trajectory needs more. The output law is the released
// one whenever the released code would not fail. The authors' sources are not edited.
// Usage: java AdaTraceDriverLong <input.dat> <epsilon> <nRuns> <outPrefix> <minX> <maxX> <minY> <maxY> <nOut>
import java.io.File;
import java.io.OutputStream;
import java.io.PrintStream;
import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.List;

public class AdaTraceDriverLong {
    public static void main(String[] a) throws Exception {
        Method find = Main.class.getDeclaredMethod("findWithMarkov", Cell.class, Cell.class, double[][].class, double[][].class, Grid.class);
        find.setAccessible(true);
        List<Trajectory> db = Main.readTrajectories(new File(a[0]));
        double eps = Double.parseDouble(a[1]);
        int runs = Integer.parseInt(a[2]), nOut = Integer.parseInt(a[8]);
        double[] w = {0.05, 0.35, 0.50, 0.10};
        PrintStream out = System.out;
        System.setOut(new PrintStream(OutputStream.nullOutputStream()));
        int longest = 0;
        for (int r = 0; r < runs; r++) {
            Grid grid = new Grid(6, Double.parseDouble(a[4]), Double.parseDouble(a[5]), Double.parseDouble(a[6]), Double.parseDouble(a[7]));
            List<GridTrajectory> g = Main.convertTrajToGridTraj(db, grid, true, w[0] * eps, (1.0 - w[0]) * eps);
            double[][] mk = Main.extractMarkovProbs(g, grid, w[1] * eps);
            TripDistribution td = new TripDistribution(g, grid, w[2] * eps);
            LengthDistribution ld = new LengthDistribution(g, grid, w[3] * eps);
            List<double[][]> step = Main.precomputeMarkov(mk, 100);
            List<GridTrajectory> syn = new ArrayList<GridTrajectory>();
            for (int n = 0; n < nOut; n++) {
                Cell[] c = td.sampleStartEndCells();
                int len = grid.findShortestLengthBetween(c[0], c[1]) + ld.getLengthSample(c[0], c[1]);
                longest = Math.max(longest, len);
                while (step.size() < len) step.add(Main.matrixMultiply(step.get(step.size() - 1), mk));
                Cell[] t = new Cell[len];
                t[0] = c[0];
                t[len - 1] = c[1];
                for (int i = 1; i < len - 1; i++)
                    t[i] = (Cell) find.invoke(null, t[i - 1], t[len - 1], step.get(1), step.get(len - i - 1), grid);
                syn.add(new GridTrajectory(t));
            }
            Main.writeToFile(Main.convertGridTrajToTraj(syn, grid), a[3] + r + ".dat");
        }
        System.setOut(out);
        System.out.println("done " + runs + " longest " + longest);
    }
}
