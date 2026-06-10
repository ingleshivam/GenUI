"use client";
import PieChartUI from "./charts/PieChartUI";

type UISchema = {
  component: string;
  title: string;
  data?: Record<string, string | number>[];
  columns?: string[];
  rows?: Record<string, string | number>[];
  stats?: { label: string; value: string; color: string }[];
};

export default function UIRenderer({ props }: { props: UISchema }) {
  if (!props?.component) return null;

  switch (props.component) {
    case "pie_chart":
      return <PieChartUI title={props.title} data={(props.data ?? []) as { name: string; value: number }[]} />;
    default:
      return <p className="text-slate-500 text-sm">Unknown component: {props.component}</p>;
  }
}
