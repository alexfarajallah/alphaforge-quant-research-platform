interface LoadingStateProps {
  label?: string;
}

export function LoadingState({ label = "Loading data..." }: LoadingStateProps) {
  return (
    <div className="rounded-lg border border-line bg-white p-5 text-sm text-muted shadow-subtle">
      {label}
    </div>
  );
}
