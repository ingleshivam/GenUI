"use client";

import { useState, useRef, useEffect } from "react";
import { useStream } from "@langchain/langgraph-sdk/react";
import { LoadExternalComponent } from "@langchain/langgraph-sdk/react-ui";
import { Send, Sparkles, Bot, User } from "lucide-react";
import UIRenderer from "@/components/UIRenderer";

// "Show pass/fail distribution as pie chart",

export default function Home() {
  const [input, setInput] = useState("");
  const bottomRef = useRef<HTMLDivElement>(null);

  const stream = useStream({
    apiUrl:
      process.env.NEXT_PUBLIC_LANGGRAPH_API_URL ?? "http://127.0.0.1:2024",
    assistantId: "agent",
  });

  const { messages, submit, values, isLoading } = stream;

  console.log("Messages : ", messages);
  console.log("Values : ", values);

  const handleSend = (q?: string) => {
    const query = q ?? input;
    if (!query.trim() || isLoading) return;
    submit({ messages: [{ type: "human", content: query }] });
    setInput("");
  };

  return (
    <main className="min-h-screen bg-[#0a0f1a] flex flex-col">
      <div className="flex flex-1 max-w-4xl mx-auto w-full gap-6 px-6 pt-6">
        <div className="flex-1 flex flex-col min-w-0">
          <div className="flex-1 overflow-y-auto space-y-4 pb-4 min-h-[420px]">
            {messages.map((message: any) => {
              const isHuman = message.type === "human";
              return (
                <div
                  key={message.id}
                  className={`flex gap-3 ${isHuman ? "justify-end" : "justify-start"}`}
                >
                  {!isHuman && (
                    <div className="w-7 h-7 rounded-full bg-emerald-950 border border-emerald-800 flex items-center justify-center flex-shrink-0 mt-1">
                      <Bot size={14} className="text-emerald-400" />
                    </div>
                  )}

                  <div className={`max-w-lg ${isHuman ? "order-first" : ""}`}>
                    {message.content && (
                      <div
                        className={`rounded-xl px-4 py-3 text-sm leading-relaxed ${
                          isHuman
                            ? "bg-emerald-900 text-emerald-100 border border-emerald-800"
                            : "bg-slate-800 text-slate-200 border border-slate-700"
                        }`}
                      >
                        {message.content}
                      </div>
                    )}

                    {values.ui
                      ?.filter((ui) => ui.metadata?.message_id === message.id)
                      .map((ui) => (
                        <div
                          key={ui.id}
                          className="mt-3 bg-[#111827] border border-slate-700 rounded-xl p-5"
                        >
                          <LoadExternalComponent
                            stream={stream}
                            message={ui}
                            components={{
                              pie_chart: (props: any) => (
                                <UIRenderer
                                  props={{ component: "pie_chart", ...props }}
                                />
                              ),
                            }}
                          />
                        </div>
                      ))}
                  </div>

                  {isHuman && (
                    <div className="w-7 h-7 rounded-full bg-slate-800 border border-slate-700 flex items-center justify-center flex-shrink-0 mt-1">
                      <User size={14} className="text-slate-400" />
                    </div>
                  )}
                </div>
              );
            })}

            {isLoading && (
              <div className="flex gap-3 items-center">
                <div className="w-7 h-7 rounded-full bg-emerald-950 border border-emerald-800 flex items-center justify-center">
                  <Bot size={14} className="text-emerald-400" />
                </div>
                <div className="bg-slate-800 border border-slate-700 rounded-xl px-4 py-3 flex items-center gap-2">
                  <div className="w-4 h-4 border-2 border-slate-600 border-t-emerald-400 rounded-full animate-spin" />
                  <span className="text-slate-400 text-sm">
                    Generating UI...
                  </span>
                </div>
              </div>
            )}

            <div ref={bottomRef} />
          </div>

          <div className="flex gap-3 pb-6 pt-2">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && handleSend()}
              placeholder="Ask anything about student data..."
              disabled={isLoading}
              className="flex-1 bg-slate-800 border border-slate-700 rounded-xl px-5 py-3.5 text-sm text-slate-100 placeholder:text-slate-600 outline-none focus:border-emerald-500 transition-colors disabled:opacity-50"
            />
            <button
              onClick={() => handleSend()}
              disabled={isLoading || !input.trim()}
              className="bg-emerald-400 text-slate-900 w-12 rounded-xl flex items-center justify-center hover:bg-emerald-300 transition-colors disabled:opacity-40 disabled:cursor-not-allowed"
            >
              <Send size={17} />
            </button>
          </div>
        </div>
      </div>
    </main>
  );
}
