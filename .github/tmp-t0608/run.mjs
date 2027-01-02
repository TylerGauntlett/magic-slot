import { loadPyodide } from "pyodide";
import fs from "fs";
const py = await loadPyodide({ packageCacheDir: "/tmp/pyo" });
await py.loadPackage(["numpy", "opencv-python"]);
for (const f of ["simulation/camera/camera.py", "software/service/focus.py", "software/service/pi_camera.py"]) {
  py.FS.mkdirTree(f.split("/").slice(0, -1).join("/")); py.FS.writeFile(f, fs.readFileSync(f)); }
await py.runPythonAsync(fs.readFileSync(".github/tmp-t0608/look.py", "utf8"));
