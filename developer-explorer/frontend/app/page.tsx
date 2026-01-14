"use client";

import { useState, useRef, useEffect } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

type ToolCallEvent = {
  step: number;
  tool_name: string;
  tool_input: Record<string, string>;
  reason: string;
};

type GoDeeperEvent = {
  step: number;
  directory: string;
  reason: string;
};

type StepEvent = (ToolCallEvent | GoDeeperEvent) & {
  type: "tool_call" | "go_deeper";
};

type Stats = {
  steps: number;
  api_calls: number;
  documents_scanned: number;
  documents_parsed: number;
  total_tokens: number;
  estimated_cost: number;
};

export default function Home() {
  const [query, setQuery] = useState("");
  const [isRunning, setIsRunning] = useState(false);
  const [steps, setSteps] = useState<StepEvent[]>([]);
  const [result, setResult] = useState<string | null>(null);
  const [stats, setStats] = useState<Stats | null>(null);
  const [status, setStatus] = useState<"ready" | "active" | "error">("ready");
  const [statusText, setStatusText] = useState("Ready");
  const wsRef = useRef<WebSocket | null>(null);
  const stepsEndRef = useRef<HTMLDivElement>(null);

  const [classification, setClassification] = useState<{
    query_type: string;
    confidence: number;
    method: string;
    reasoning: string;
  } | null>(null);

  const [decomposition, setDecomposition] = useState<{
    original_query: string;
    sub_queries: string[];
    reasoning: string;
  } | null>(null);

  const [conversationalResponse, setConversationalResponse] = useState<{
    message: string;
    suggested_queries: string[];
  } | null>(null);

  const toolStyles: Record<string, string> = {
    scan_folder: "bg-blue-500/10 border-l-blue-500",
    preview_file: "bg-purple-500/10 border-l-purple-500",
    parse_file: "bg-green-500/10 border-l-green-500",
    read: "bg-purple-500/10 border-l-purple-500",
    grep: "bg-amber-500/10 border-l-amber-500",
    glob: "bg-amber-500/10 border-l-amber-500",
  };

  useEffect(() => {
    stepsEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [steps]);

  const startExploration = () => {
    if (!query.trim() || isRunning) return;

    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }

    setIsRunning(true);
    setSteps([]);
    setResult(null);
    setStats(null);
    setStatus("active");
    setStatusText("Connecting");
    setClassification(null);
    setDecomposition(null);
    setConversationalResponse(null);

    const wsUrl = `ws://${window.location.hostname}:8000/ws/explore`;
    const ws = new WebSocket(wsUrl);

    ws.onopen = () => {
      setStatusText("Executing");
      // No folder parameter - backend uses hardcoded docs/
      ws.send(JSON.stringify({ task: query }));
    };

    ws.onmessage = (e) => {
      const msg = JSON.parse(e.data);

      switch (msg.type) {
        case "classification":
          setClassification(msg.data);
          setStatusText("Classifying query");
          break;
        case "decomposition":
          setDecomposition(msg.data);
          setStatusText("Decomposing query");
          break;
        case "conversational_response":
          setConversationalResponse(msg.data);
          setIsRunning(false);
          setStatus("ready");
          setStatusText("Ready");
          break;
        case "tool_call":
          setSteps((prev) => [...prev, { ...msg.data, type: "tool_call" }]);
          break;
        case "go_deeper":
          setSteps((prev) => [...prev, { ...msg.data, type: "go_deeper" }]);
          break;
        case "complete":
          setResult(msg.data.final_result || "No result");
          setStats(msg.data.stats);
          setStatus("ready");
          setStatusText("Complete");
          setIsRunning(false);
          break;
        case "error":
          setResult(`Error: ${msg.data.message}`);
          setStatus("error");
          setStatusText("Error");
          setIsRunning(false);
          break;
      }
    };

    ws.onerror = () => {
      setResult("Connection failed. Is the server running?");
      setStatus("error");
      setStatusText("Error");
      setIsRunning(false);
    };

    ws.onclose = () => {
      setIsRunning(false);
    };

    wsRef.current = ws;
  };

  const formatNumber = (n: number) => {
    if (n >= 1e6) return (n / 1e6).toFixed(1) + "M";
    if (n >= 1e3) return (n / 1e3).toFixed(1) + "K";
    return n.toString();
  };

  const renderResult = (text: string) => {
    const parts = text.split(/(\[Source:[^\]]+\])/g);
    return parts.map((part, i) => {
      if (part.startsWith("[Source:")) {
        return (
          <Badge key={i} variant="secondary" className="bg-accent/20 text-accent mx-1">
            {part}
          </Badge>
        );
      }
      return <span key={i}>{part}</span>;
    });
  };

  return (
    <main className="min-h-screen bg-background p-10">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <header className="flex justify-between items-end border-b-2 border-foreground pb-5 mb-10">
          <div className="flex items-baseline gap-4">
            <h1 className="font-serif text-5xl tracking-tight">developer-explorer</h1>
          </div>
          <div className="flex items-center gap-2 text-[10px] uppercase tracking-widest">
            <div
              className={`w-2 h-2 rounded-full ${
                status === "active"
                  ? "bg-green-500"
                  : status === "error"
                  ? "bg-red-500"
                  : "bg-muted-foreground"
              }`}
            />
            <span>{statusText}</span>
          </div>
        </header>

        {/* Query Input */}
        <section className="mb-10">
          <label className="block text-[10px] text-muted-foreground uppercase tracking-widest mb-3">
            Query
          </label>
          <div className="flex gap-0">
            <Input
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyPress={(e) => e.key === "Enter" && !isRunning && startExploration()}
              placeholder="What would you like to know about your documents?"
              className="flex-1 border-r-0"
            />
            <Button
              onClick={startExploration}
              disabled={isRunning || !query.trim()}
              className="px-8"
            >
              Execute
            </Button>
          </div>
        </section>

        {/* Progress Bar */}
        {isRunning && (
          <div className="h-1 bg-border mb-10 overflow-hidden">
            <div className="h-full bg-accent w-1/3 animate-pulse" />
          </div>
        )}

        {/* Classification Badge */}
        {classification && (
          <div className="mb-6 flex items-center gap-3">
            <Badge
              variant={classification.query_type === "search" ? "default" : "secondary"}
              className="text-xs"
            >
              {classification.query_type === "conversational" ? "Conversational Query" : "Search Query"}
            </Badge>
            <span className="text-xs text-muted-foreground">
              ({classification.method}, {(classification.confidence * 100).toFixed(0)}% confidence)
            </span>
          </div>
        )}

        {/* Conversational Response */}
        {conversationalResponse && (
          <Card className="mb-10 bg-blue-50 dark:bg-blue-950/20 border-blue-200 dark:border-blue-800">
            <CardContent className="pt-6">
              <p className="mb-4 whitespace-pre-wrap leading-relaxed">{conversationalResponse.message}</p>
              {conversationalResponse.suggested_queries.length > 0 && (
                <div>
                  <p className="text-sm font-semibold mb-2">Try these queries:</p>
                  <div className="space-y-2">
                    {conversationalResponse.suggested_queries.map((sq, i) => (
                      <button
                        key={i}
                        onClick={() => setQuery(sq)}
                        className="block text-left text-sm text-blue-600 dark:text-blue-400 hover:underline"
                      >
                        • {sq}
                      </button>
                    ))}
                  </div>
                </div>
              )}
            </CardContent>
          </Card>
        )}

        {/* Decomposition Display */}
        {decomposition && !conversationalResponse && (
          <Card className="mb-10">
            <CardContent className="pt-6">
              <details className="cursor-pointer">
                <summary className="font-semibold mb-3">
                  Query Decomposition ({decomposition.sub_queries.length} sub-queries)
                </summary>
                <ul className="ml-6 list-disc space-y-1 text-sm mb-3">
                  {decomposition.sub_queries.map((sq, i) => (
                    <li key={i}>{sq}</li>
                  ))}
                </ul>
                <p className="text-xs text-muted-foreground italic">{decomposition.reasoning}</p>
              </details>
            </CardContent>
          </Card>
        )}

        {/* Main Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-10 mb-10">
          {/* Execution Log */}
          <Card>
            <CardHeader>
              <CardTitle>
                Execution Log{" "}
                {steps.length > 0 && (
                  <span className="ml-2 font-normal text-muted-foreground">
                    {steps.length} {steps.length === 1 ? "step" : "steps"}
                  </span>
                )}
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="max-h-[500px] overflow-y-auto space-y-0.5">
                {steps.length === 0 ? (
                  <div className="flex flex-col items-center justify-center h-64 text-center">
                    <p className="font-serif text-2xl italic text-muted-foreground mb-2">
                      Awaiting query...
                    </p>
                    <p className="text-xs text-muted-foreground">
                      Enter a question to begin document exploration
                    </p>
                  </div>
                ) : (
                  steps.map((step, i) => {
                    const isToolCall = step.type === "tool_call";
                    const tool_name = isToolCall
                      ? (step as ToolCallEvent).tool_name
                      : "navigate";
                    const target = isToolCall
                      ? ((step as ToolCallEvent).tool_input.directory ||
                          (step as ToolCallEvent).tool_input.file_path ||
                          "")
                      : (step as GoDeeperEvent).directory;

                    return (
                      <div
                        key={i}
                        className={`border-l-4 bg-muted/30 p-4 ${
                          toolStyles[tool_name] || "border-l-muted-foreground"
                        }`}
                      >
                        <div className="flex justify-between items-baseline mb-2">
                          <span className="font-bold text-xs">#{step.step}</span>
                          <Badge variant="outline" className="text-[10px]">
                            {tool_name}
                          </Badge>
                        </div>
                        {target && (
                          <div className="text-xs text-muted-foreground mb-2">
                            → {target}
                          </div>
                        )}
                        <div className="text-xs italic text-muted-foreground leading-relaxed">
                          {step.reason}
                        </div>
                      </div>
                    );
                  })
                )}
                <div ref={stepsEndRef} />
              </div>
            </CardContent>
          </Card>

          {/* Response */}
          <Card>
            <CardHeader>
              <CardTitle>Response</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="max-h-[500px] overflow-y-auto">
                {result ? (
                  <div className="text-sm leading-loose whitespace-pre-wrap">
                    {renderResult(result)}
                  </div>
                ) : (
                  <div className="flex flex-col items-center justify-center h-64 text-center">
                    <p className="font-serif text-2xl italic text-muted-foreground mb-2">
                      No results yet
                    </p>
                    <p className="text-xs text-muted-foreground">
                      Results with citations will appear here
                    </p>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Stats */}
        {stats && (
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-5 border-t-2 border-foreground pt-10">
            <div className="text-center">
              <div className="font-serif text-3xl font-bold">{stats.steps}</div>
              <div className="text-[10px] uppercase tracking-widest text-muted-foreground mt-1">
                Steps
              </div>
            </div>
            <div className="text-center">
              <div className="font-serif text-3xl font-bold">
                {stats.documents_scanned}
              </div>
              <div className="text-[10px] uppercase tracking-widest text-muted-foreground mt-1">
                Scanned
              </div>
            </div>
            <div className="text-center">
              <div className="font-serif text-3xl font-bold">
                {stats.documents_parsed}
              </div>
              <div className="text-[10px] uppercase tracking-widest text-muted-foreground mt-1">
                Parsed
              </div>
            </div>
            <div className="text-center">
              <div className="font-serif text-3xl font-bold">{stats.api_calls}</div>
              <div className="text-[10px] uppercase tracking-widest text-muted-foreground mt-1">
                API Calls
              </div>
            </div>
            <div className="text-center">
              <div className="font-serif text-3xl font-bold">
                {formatNumber(stats.total_tokens)}
              </div>
              <div className="text-[10px] uppercase tracking-widest text-muted-foreground mt-1">
                Tokens
              </div>
            </div>
            <div className="text-center">
              <div className="font-serif text-3xl font-bold">
                ${stats.estimated_cost.toFixed(4)}
              </div>
              <div className="text-[10px] uppercase tracking-widest text-muted-foreground mt-1">
                Est. Cost
              </div>
            </div>
          </div>
        )}

        {/* Footer */}
        <footer className="mt-20 pt-5 border-t border-border text-center text-[10px] text-muted-foreground">
          Powered by Gemini Flash · Documents parsed with Docling · Searches docs/ folder
        </footer>
      </div>
    </main>
  );
}
