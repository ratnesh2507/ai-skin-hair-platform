import { useState, useRef, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import MainLayout from "../layouts/MainLayout";
import { Upload, Camera, X, Loader2, ImageIcon, RefreshCw } from "lucide-react";
import toast from "react-hot-toast";
import axios from "../api/axiosInstance";
import { useAnalysisStore } from "../store/analysisStore";
import { useNavigate } from "react-router-dom";

type UploadMode = "idle" | "preview" | "uploading" | "done";

export default function ImageAnalysis() {
  const [mode, setMode] = useState<UploadMode>("idle");
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [file, setFile] = useState<File | null>(null);
  const [analysisType, setAnalysisType] = useState<"skin" | "hair">("skin");
  const [dragOver, setDragOver] = useState(false);

  const fileInputRef = useRef<HTMLInputElement>(null);
  const cameraInputRef = useRef<HTMLInputElement>(null);
  const navigate = useNavigate();

  const loadPreview = (f: File) => {
    setFile(f);
    const url = URL.createObjectURL(f);
    setPreviewUrl(url);
    setMode("preview");
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0];
    if (!f) return;
    if (!f.type.startsWith("image/")) {
      toast.error("Please upload a valid image file.");
      return;
    }
    loadPreview(f);
  };

  const handleDrop = useCallback((e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    setDragOver(false);
    const f = e.dataTransfer.files?.[0];
    if (!f) return;
    if (!f.type.startsWith("image/")) {
      toast.error("Please upload a valid image file.");
      return;
    }
    loadPreview(f);
  }, []);

  const handleReset = () => {
    setMode("idle");
    setPreviewUrl(null);
    setFile(null);
    if (fileInputRef.current) fileInputRef.current.value = "";
    if (cameraInputRef.current) cameraInputRef.current.value = "";
  };

  const handleSubmit = async () => {
    if (!file) return;
    setMode("uploading");

    try {
      const formData = new FormData();
      formData.append("image", file);
      formData.append("type", analysisType);

      const res = await axios.post("/submissions/image", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });

      useAnalysisStore.getState().setAnalysis({
        mode: "image",
        predictedCondition: res.data.predictedCondition,
        confidence: res.data.confidence,
        products: res.data.products ?? res.data.recommendedProducts ?? [],
        analysisDetails: res.data.analysisDetails,
      });

      toast.success("Analysis complete!");
      navigate("/results");
    } catch (err: any) {
      toast.error(err.response?.data?.message || "Something went wrong.");
      setMode("preview");
    }
  };

  return (
    <MainLayout>
      <motion.div
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.35 }}
        className="max-w-2xl mx-auto py-12 px-4"
      >
        {/* Header */}
        <div className="text-center mb-10">
          <h2 className="text-3xl font-semibold text-brand-700 mb-2">
            Image Analysis
          </h2>
          <p className="text-gray-500 text-sm">
            Upload a photo or take one now — our AI will analyse your skin or
            hair and recommend the best products.
          </p>
        </div>

        {/* Type Toggle */}
        <div className="flex justify-center mb-8">
          <div className="inline-flex bg-brand-50 border border-brand-100 rounded-xl p-1 gap-1">
            {(["skin", "hair"] as const).map((t) => (
              <button
                key={t}
                onClick={() => setAnalysisType(t)}
                className={`px-6 py-2 rounded-lg text-sm font-medium transition-all ${
                  analysisType === t
                    ? "bg-brand-600 text-white shadow-sm"
                    : "text-brand-600 hover:bg-brand-100"
                }`}
              >
                {t.charAt(0).toUpperCase() + t.slice(1)}
              </button>
            ))}
          </div>
        </div>

        {/* Upload Area */}
        <AnimatePresence mode="wait">
          {mode === "idle" && (
            <motion.div
              key="idle"
              initial={{ opacity: 0, scale: 0.97 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.97 }}
              transition={{ duration: 0.2 }}
            >
              {/* Drag & Drop Zone */}
              <div
                onDragOver={(e) => {
                  e.preventDefault();
                  setDragOver(true);
                }}
                onDragLeave={() => setDragOver(false)}
                onDrop={handleDrop}
                onClick={() => fileInputRef.current?.click()}
                className={`relative cursor-pointer rounded-2xl border-2 border-dashed transition-all p-12 text-center ${
                  dragOver
                    ? "border-brand-500 bg-brand-50 scale-[1.01]"
                    : "border-brand-200 bg-white hover:border-brand-400 hover:bg-brand-50/50"
                }`}
              >
                <div className="flex flex-col items-center gap-3 pointer-events-none">
                  <div className="w-14 h-14 rounded-2xl bg-brand-50 border border-brand-100 flex items-center justify-center">
                    <ImageIcon className="w-6 h-6 text-brand-500" />
                  </div>
                  <div>
                    <p className="text-sm font-medium text-gray-700">
                      Drag & drop your photo here
                    </p>
                    <p className="text-xs text-gray-400 mt-1">
                      PNG, JPG, WEBP up to 10 MB
                    </p>
                  </div>
                  <span className="text-xs text-brand-500 font-medium underline underline-offset-2">
                    or click to browse
                  </span>
                </div>
              </div>

              {/* Hidden file input */}
              <input
                ref={fileInputRef}
                type="file"
                accept="image/*"
                className="hidden"
                onChange={handleFileChange}
              />

              {/* Divider */}
              <div className="flex items-center gap-3 my-5">
                <div className="flex-1 h-px bg-brand-100" />
                <span className="text-xs text-gray-400">or</span>
                <div className="flex-1 h-px bg-brand-100" />
              </div>

              {/* Camera button */}
              <button
                onClick={() => cameraInputRef.current?.click()}
                className="w-full flex items-center justify-center gap-2 py-3 rounded-xl border border-brand-200 bg-white text-brand-600 text-sm font-medium hover:bg-brand-50 transition"
              >
                <Camera className="w-4 h-4" />
                Take a Photo
              </button>

              {/* Hidden camera input */}
              <input
                ref={cameraInputRef}
                type="file"
                accept="image/*"
                capture="environment"
                className="hidden"
                onChange={handleFileChange}
              />
            </motion.div>
          )}

          {(mode === "preview" || mode === "uploading") && previewUrl && (
            <motion.div
              key="preview"
              initial={{ opacity: 0, scale: 0.97 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.97 }}
              transition={{ duration: 0.2 }}
              className="bg-white rounded-2xl border border-brand-100 shadow-sm overflow-hidden"
            >
              {/* Image preview */}
              <div className="relative">
                <img
                  src={previewUrl}
                  alt="Preview"
                  className="w-full max-h-72 object-cover"
                />
                {mode === "uploading" && (
                  <div className="absolute inset-0 bg-white/60 backdrop-blur-sm flex items-center justify-center">
                    <div className="flex flex-col items-center gap-3">
                      <Loader2 className="w-8 h-8 text-brand-600 animate-spin" />
                      <p className="text-sm text-brand-700 font-medium">
                        Analysing your photo…
                      </p>
                    </div>
                  </div>
                )}
                {mode === "preview" && (
                  <button
                    onClick={handleReset}
                    className="absolute top-3 right-3 w-8 h-8 rounded-full bg-white/90 shadow flex items-center justify-center hover:bg-white transition"
                  >
                    <X className="w-4 h-4 text-gray-600" />
                  </button>
                )}
              </div>

              {/* Footer */}
              <div className="p-5 flex items-center justify-between gap-3">
                <div className="text-sm text-gray-500 truncate max-w-[60%]">
                  <span className="font-medium text-gray-700">
                    {file?.name}
                  </span>
                  <span className="ml-2 text-xs text-gray-400">
                    {file ? (file.size / 1024 / 1024).toFixed(2) + " MB" : ""}
                  </span>
                </div>

                <div className="flex gap-2 shrink-0">
                  <button
                    onClick={handleReset}
                    disabled={mode === "uploading"}
                    className="flex items-center gap-1.5 px-4 py-2 rounded-xl border border-brand-200 text-sm text-brand-600 hover:bg-brand-50 transition disabled:opacity-40"
                  >
                    <RefreshCw className="w-3.5 h-3.5" />
                    Change
                  </button>
                  <button
                    onClick={handleSubmit}
                    disabled={mode === "uploading"}
                    className="flex items-center gap-1.5 px-5 py-2 rounded-xl bg-brand-600 text-white text-sm font-medium hover:bg-brand-700 transition shadow-sm disabled:opacity-50"
                  >
                    {mode === "uploading" ? (
                      <>
                        <Loader2 className="w-3.5 h-3.5 animate-spin" />
                        Analysing…
                      </>
                    ) : (
                      <>
                        <Upload className="w-3.5 h-3.5" />
                        Analyse
                      </>
                    )}
                  </button>
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        {/* Helper note */}
        <p className="text-center text-xs text-gray-400 mt-6">
          For best results, use a clear, well-lit photo with your face or scalp
          visible.
        </p>
      </motion.div>
    </MainLayout>
  );
}
