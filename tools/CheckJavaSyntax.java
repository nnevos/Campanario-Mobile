import com.sun.source.util.JavacTask;
import javax.tools.*;
import java.nio.file.*;
import java.util.*;
public class CheckJavaSyntax {
    public static void main(String[] args) throws Exception {
        var compiler = ToolProvider.getSystemJavaCompiler();
        var diagnostics = new DiagnosticCollector<JavaFileObject>();
        try (var fm = compiler.getStandardFileManager(diagnostics, null, null);
             var paths = Files.walk(Path.of(args[0]))) {
            var files = paths.filter(p -> p.toString().endsWith(".java")).toList();
            if (files.isEmpty()) throw new IllegalStateException("No Java sources");
            var task = (JavacTask) compiler.getTask(null, fm, diagnostics,
                List.of("--release", "17", "-proc:none"), null, fm.getJavaFileObjectsFromPaths(files));
            for (var unit : task.parse()) System.out.println("Parsed: " + unit.getSourceFile().getName());
            for (var d : diagnostics.getDiagnostics()) System.err.println(d);
            if (diagnostics.getDiagnostics().stream().anyMatch(d -> d.getKind() == Diagnostic.Kind.ERROR)) System.exit(1);
            System.out.println("Java syntax OK: " + files.size() + " files");
        }
    }
}
