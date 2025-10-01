import React, { useState, useRef } from "react";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Tabs, TabsList, TabsTrigger, TabsContent } from "@/components/ui/tabs";
import { Checkbox } from "@/components/ui/checkbox";
import { RadioGroup, RadioGroupItem } from "@/components/ui/radio-group";
import { Progress } from "@/components/ui/progress";
import { Loader2 } from "lucide-react";

/**
 * Root component housing both the "Datasets" upload tab and the "Graph" tab.
 * Graph rendering is still handled by legacy index.html / Vis‑Network; we only
 * mount that div when the user switches to the Graph tab.
 */
export default function App() {
  const [tab, setTab] = useState("datasets");

  // --------------------------------------------------
  // Upload state
  // --------------------------------------------------
  const [jsonFiles, setJsonFiles] = useState<File[]>([]);
  const [imageFiles, setImageFiles] = useState<File[]>([]);
  const [keepEdges, setKeepEdges] = useState(true);
  const [kwMode, setKwMode] = useState("all");
  const [goodKw, setGoodKw] = useState("");
  const [badKw, setBadKw] = useState("");
  const [taskId, setTaskId] = useState<string | null>(null);
  const [progress, setProgress] = useState(0);
  const progressTimer = useRef<number | null>(null);
  const [edgeOverride, setEdgeOverride] = useState<null | "dict" | "triple">(null);

  // --------------------------------------------------
  // Helpers
  // --------------------------------------------------
  const pollTask = (id: string) => {
    if (progressTimer.current) window.clearInterval(progressTimer.current);
    progressTimer.current = window.setInterval(async () => {
      const res = await fetch(`/tasks/${id}`).then((r) => r.json());
      setProgress(res.progress ?? 0);
      if (res.status === "done") {
        window.clearInterval(progressTimer.current!);
        setTaskId(null);
      }
    }, 900);
  };

  const handleBuild = async () => {
    if (!jsonFiles.length) return alert("Select at least one JSON file");

    // 1) Upload JSONs via simple fetch / FormData → backend expects paths, so we
    //    stream them to a temp upload folder before calling /graph/build.
    const form = new FormData();
    jsonFiles.forEach((f) => form.append("files", f));
    const up = await fetch("/upload", {  // assume an /upload endpoint exists
      method: "POST",
      body: form,
    }).then((r) => r.json());

    // 2) Build graph
    const body = {
      files: up.paths,
      keep_edges: keepEdges,
      kw_mode: kwMode,
      good_kw: goodKw,
      bad_kw: badKw,
    } as any;
    if (edgeOverride) body.edge_override = edgeOverride;

    const res = await fetch("/graph/build", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });

    if (res.status === 422) {
      const { edge_format_error } = await res.json();
      // Show override popup
      if (edge_format_error) {
        alert("Edge format ambiguous. Please choose the correct pattern.");
        return;
      }
    }

    const out = await res.json();
    if (out.immediate) {
      alert(`Graph built with ${out.nodes} nodes / ${out.edges} edges`);
    } else {
      setTaskId(out.task_id);
      pollTask(out.task_id);
    }
  };

  const handleImages = async () => {
    if (!imageFiles.length) return alert("No images selected");
    const form = new FormData();
    imageFiles.forEach((f) => form.append("files", f));
    await fetch("/images/upload", { method: "POST", body: form });
    const { task_id } = await fetch("/images/embed", { method: "POST" }).then((r) => r.json());
    setTaskId(task_id);
    pollTask(task_id);
  };

  return (
    <div className="h-screen w-screen flex flex-col bg-gray-50">
      <Tabs value={tab} onValueChange={setTab} className="flex-1 flex flex-col">
        <TabsList className="w-full justify-center bg-white shadow p-2">
          <TabsTrigger value="datasets">Datasets</TabsTrigger>
          <TabsTrigger value="graph">Graph</TabsTrigger>
        </TabsList>

        {/* ------------------ Datasets Tab ------------------ */}
        <TabsContent value="datasets" className="p-6 overflow-auto">
          <div className="grid gap-4 max-w-3xl mx-auto">
            <Card className="shadow-lg">
              <CardContent className="p-6 space-y-4">
                {/* JSON picker */}
                <div>
                  <label className="block text-sm font-medium mb-1">JSON files</label>
                  <Input type="file" multiple accept="application/json" onChange={(e) => setJsonFiles(Array.from(e.target.files ?? []))} />
                </div>
                {/* Image picker */}
                <div>
                  <label className="block text-sm font-medium mb-1">Image folder / files</label>
                  <Input type="file" multiple webkitdirectory="true" onChange={(e) => setImageFiles(Array.from(e.target.files ?? []))} />
                </div>
                {/* Options */}
                <div className="grid grid-cols-2 gap-4">
                  <div className="flex items-center space-x-2">
                    <Checkbox checked={keepEdges} onCheckedChange={(v) => setKeepEdges(Boolean(v))} id="edges" />
                    <label htmlFor="edges" className="text-sm">Keep original edges</label>
                  </div>
                  <div>
                    <span className="text-sm font-medium">Keyword mode</span>
                    <RadioGroup value={kwMode} onValueChange={setKwMode} className="flex space-x-2 mt-1">
                      <RadioGroupItem value="all" id="m1" /><label htmlFor="m1" className="text-sm">All</label>
                      <RadioGroupItem value="good" id="m2" /><label htmlFor="m2" className="text-sm">Good</label>
                      <RadioGroupItem value="good-bad" id="m3" /><label htmlFor="m3" className="text-sm">Good‑Bad</label>
                    </RadioGroup>
                  </div>
                </div>
                {/* Keyword textareas */}
                <div className="grid grid-cols-2 gap-4">
                  <Textarea placeholder="Good keywords (comma‑separated)" value={goodKw} onChange={(e) => setGoodKw(e.target.value)} />
                  <Textarea placeholder="Bad keywords (comma‑separated)" value={badKw} onChange={(e) => setBadKw(e.target.value)} />
                </div>

                {/* Build buttons */}
                <div className="flex space-x-4">
                  <Button onClick={handleBuild}>Build Graph</Button>
                  <Button variant="secondary" onClick={handleImages}>Process Images</Button>
                </div>

                {/* Progress bar */}
                {taskId && (
                  <div className="flex items-center space-x-2 pt-4">
                    <Loader2 className="animate-spin" />
                    <Progress value={progress} className="flex-1" />
                    <span className="text-sm w-12 text-right">{progress}%</span>
                  </div>
                )}
              </CardContent>
            </Card>
          </div>
        </TabsContent>

        {/* ------------------ Graph Tab ------------------ */}
        <TabsContent value="graph" className="flex-1">
          {/* The existing Vis‑Network canvas lives in index.html; we simply show the iframe or div here. */}
          <iframe src="/graph.html" title="Graph" className="w-full h-full border-none" />
        </TabsContent>
      </Tabs>
    </div>
  );
}
