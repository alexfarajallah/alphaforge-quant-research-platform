import type { ArtifactInfo } from "../api/types";

interface ArtifactLinksProps {
  artifacts: ArtifactInfo[];
}

export function ArtifactLinks({ artifacts }: ArtifactLinksProps) {
  if (artifacts.length === 0) {
    return (
      <div className="rounded-lg border border-dashed border-line bg-white p-5 text-sm text-muted">
        No artifact metadata is available for this run.
      </div>
    );
  }

  return (
    <div className="rounded-lg border border-line bg-white p-4 shadow-subtle">
      <h3 className="text-sm font-semibold text-ink">Artifacts</h3>
      <div className="mt-3 grid gap-2">
        {artifacts.map((artifact) => (
          <div
            key={`${artifact.name}-${artifact.path}`}
            className="rounded-md border border-line bg-slate-50 p-3 text-sm"
          >
            <div className="font-semibold text-ink">{artifact.name}</div>
            {artifact.url ? (
              <a className="text-accent underline" href={artifact.url}>
                Download
              </a>
            ) : (
              <div className="mt-1 break-all font-mono text-xs text-muted">{artifact.path}</div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
