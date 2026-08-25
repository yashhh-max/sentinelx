"use client";

import React, { useState } from "react";
import { 
  Upload, 
  FileCode, 
  CheckCircle2, 
  AlertTriangle, 
  Hash, 
  Play, 
  Sparkles,
  ShieldCheck,
  Loader2
} from "lucide-react";
import { fetchSampleContent, evaluateCompliance, ComplianceAuditResponse } from "@/lib/api";

interface ConfigurationUploadProps {
  onAuditSuccess?: (result: ComplianceAuditResponse) => void;
}

export const ConfigurationUpload: React.FC<ConfigurationUploadProps> = ({ onAuditSuccess }) => {
  const [filename, setFilename] = useState("synthetic_cisco_ios_router.cfg");
  const [content, setContent] = useState("");
  const [framework, setFramework] = useState("ALL");
  const [loading, setLoading] = useState(false);
  const [auditResult, setAuditResult] = useState<ComplianceAuditResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const loadSample = async (sampleId: string) => {
    try {
      setLoading(true);
      setError(null);
      const res = await fetchSampleContent(sampleId);
      setFilename(res.filename);
      setContent(res.content);
      setAuditResult(null);
    } catch (err: any) {
      setError(err.message || "Failed to load sample config");
    } finally {
      setLoading(false);
    }
  };

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setFilename(file.name);
    const reader = new FileReader();
    reader.onload = (event) => {
      setContent(event.target?.result as string);
      setAuditResult(null);
    };
    reader.readAsText(file);
  };

  const handleAudit = async () => {
    if (!content.trim()) {
      setError("Please select a sample configuration or upload a configuration file first.");
      return;
    }

    try {
      setLoading(true);
      setError(null);
      const auditId = `audit-${Date.now().toString(36)}`;
      const result = await evaluateCompliance(filename, content, framework, auditId);
      setAuditResult(result);
      if (onAuditSuccess) {
        onAuditSuccess(result);
      }
    } catch (err: any) {
      setError(err.message || "Failed to audit configuration");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Sample Benchmark Quick Selector */}
      <div className="bg-soc-panel border border-soc-border rounded-xl p-5 shadow-lg">
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center space-x-2">
            <Sparkles className="w-4 h-4 text-cyan-400" />
            <h3 className="text-sm font-bold text-white font-mono uppercase tracking-wider">
              1-Click Synthetic Benchmark Loaders
            </h3>
          </div>
          <span className="text-[11px] font-mono text-slate-400">SIH26155 Verified Profiles</span>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
          <button
            type="button"
            onClick={() => loadSample("cisco-ios-router")}
            className="flex items-center justify-between p-3 rounded-lg bg-slate-900/90 border border-slate-800 hover:border-cyan-500/60 hover:bg-slate-800/80 transition-all text-left group"
          >
            <div>
              <div className="text-xs font-bold text-white group-hover:text-cyan-300 font-mono">Cisco IOS Router</div>
              <div className="text-[10px] text-slate-400 mt-0.5">Insecure: Telnet, SSH v1, No AAA</div>
            </div>
            <span className="text-[10px] font-mono text-cyan-400 bg-cyan-950 px-1.5 py-0.5 rounded border border-cyan-800">
              Cisco
            </span>
          </button>

          <button
            type="button"
            onClick={() => loadSample("juniper-srx-firewall")}
            className="flex items-center justify-between p-3 rounded-lg bg-slate-900/90 border border-slate-800 hover:border-emerald-500/60 hover:bg-slate-800/80 transition-all text-left group"
          >
            <div>
              <div className="text-xs font-bold text-white group-hover:text-emerald-300 font-mono">Juniper SRX Firewall</div>
              <div className="text-[10px] text-slate-400 mt-0.5">Hardened: SSH v2, Syslog, Radius</div>
            </div>
            <span className="text-[10px] font-mono text-emerald-400 bg-emerald-950 px-1.5 py-0.5 rounded border border-emerald-800">
              Juniper
            </span>
          </button>

          <button
            type="button"
            onClick={() => loadSample("unknown-vendor-x-switch")}
            className="flex items-center justify-between p-3 rounded-lg bg-slate-900/90 border border-slate-800 hover:border-amber-500/60 hover:bg-slate-800/80 transition-all text-left group"
          >
            <div>
              <div className="text-xs font-bold text-white group-hover:text-amber-300 font-mono">Vendor-X Switch</div>
              <div className="text-[10px] text-slate-400 mt-0.5">Unseen: set xyz-timeout 900</div>
            </div>
            <span className="text-[10px] font-mono text-amber-400 bg-amber-950 px-1.5 py-0.5 rounded border border-amber-800">
              Unknown
            </span>
          </button>
        </div>
      </div>

      {/* Editor & Upload Section */}
      <div className="bg-soc-panel border border-soc-border rounded-xl p-5 shadow-lg space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
          <div className="flex items-center space-x-2">
            <FileCode className="w-4 h-4 text-cyan-400" />
            <h3 className="text-sm font-bold text-white font-mono uppercase tracking-wider">
              Configuration Content
            </h3>
            <span className="text-xs font-mono text-slate-400">({filename})</span>
          </div>

          <div className="flex items-center space-x-3">
            <select
              value={framework}
              onChange={(e) => setFramework(e.target.value)}
              className="bg-slate-900 text-xs font-mono text-cyan-300 border border-slate-700 rounded-lg px-2.5 py-1.5 focus:outline-none focus:border-cyan-500"
            >
              <option value="ALL">Framework: CIS & NIST (ALL)</option>
              <option value="CIS">Framework: CIS Benchmark</option>
              <option value="NIST_SP800_53">Framework: NIST SP 800-53</option>
            </select>

            <label className="cursor-pointer inline-flex items-center space-x-1.5 px-3 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-xs font-mono text-slate-200 border border-slate-700 transition-colors">
              <Upload className="w-3.5 h-3.5 text-cyan-400" />
              <span>Upload File</span>
              <input type="file" onChange={handleFileUpload} className="hidden" accept=".cfg,.txt,.conf" />
            </label>
          </div>
        </div>

        {/* Text Area */}
        <textarea
          value={content}
          onChange={(e) => {
            setContent(e.target.value);
            setAuditResult(null);
          }}
          placeholder="Paste network configuration text here, or select a synthetic benchmark loader above..."
          rows={9}
          className="w-full bg-soc-bg border border-slate-800 rounded-lg p-3.5 text-xs font-mono text-slate-300 focus:outline-none focus:border-cyan-500 transition-colors resize-y selection:bg-cyan-500/30 selection:text-cyan-200"
        />

        {error && (
          <div className="p-3 rounded-lg bg-rose-950/60 border border-rose-800 text-xs text-rose-300 flex items-center space-x-2">
            <AlertTriangle className="w-4 h-4 text-rose-400 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <div className="flex items-center justify-between pt-2">
          <div className="text-[11px] font-mono text-slate-400">
            {content ? `${content.split("\n").length} Lines | ${content.length} Bytes` : "No configuration loaded"}
          </div>

          <button
            type="button"
            onClick={handleAudit}
            disabled={loading || !content.trim()}
            className="inline-flex items-center space-x-2 px-5 py-2.5 rounded-lg bg-cyan-500 hover:bg-cyan-400 disabled:opacity-50 text-slate-950 font-bold text-xs shadow-lg shadow-cyan-500/20 transition-all font-mono"
          >
            {loading ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                <span>Auditing Configuration & Evaluating Rules...</span>
              </>
            ) : (
              <>
                <ShieldCheck className="w-4 h-4" />
                <span>Run Full Compliance Audit</span>
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  );
};
