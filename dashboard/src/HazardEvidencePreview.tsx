import type { TamilNaduHazard } from "./tamilNaduHazards";

const EVIDENCE_BY_CODE: Record<string, string> = {
  "RS-CHN": "/evidence/stopped-truck.jpg",
  "RS-CGL": "/evidence/rs-cgl.jpg",
  "RS-TLR": "/evidence/work-zone.jpg",
  "RS-KPM": "/evidence/night-visibility.jpg",
  "RS-TDV": "/evidence/rs-tdv.jpg",
  "RS-VLR": "/evidence/rs-vlr.jpg",
  "RS-SLM": "/evidence/rs-slm.jpg",
  "RS-TNJ": "/evidence/rs-tnj.jpg",
  "RS-TRY": "/evidence/rs-try.jpg",
  "RS-CBE": "/evidence/waterlogging.jpg",
  "RS-MDU": "/evidence/rs-mdu.jpg",
  "RS-TVL": "/evidence/rs-tvl.jpg",
};

function evidenceImageFor(hazard: TamilNaduHazard): string {
  if (EVIDENCE_BY_CODE[hazard.code]) return EVIDENCE_BY_CODE[hazard.code];
  switch (hazard.category) {
    case "Work zone":
      return "/evidence/work-zone.jpg";
    case "Visibility hazard":
    case "Blind curve":
      return "/evidence/night-visibility.jpg";
    case "Surface hazard":
      return "/evidence/waterlogging.jpg";
    default:
      return "/evidence/stopped-truck.jpg";
  }
}

export function HazardEvidencePreview({ hazard }: { hazard: TamilNaduHazard }) {
  const src = import.meta.env.BASE_URL + evidenceImageFor(hazard).replace(/^\//, "");
  const badgeColor = hazard.severity === "High" ? "#c24b12" : "#b86b00";

  return (
    <figure style={{ margin: "10px 0", borderRadius: 10, overflow: "hidden", border: "1px solid #d8e3eb", background: "#0f1c2b" }}>
      <div style={{ position: "relative" }}>
        <img
          src={src}
          alt={`Illustrative fixed roadside camera view for ${hazard.title} at ${hazard.corridor}`}
          style={{ display: "block", width: "100%", height: "auto", aspectRatio: "16 / 9", objectFit: "cover" }}
        />
        <span
          style={{
            position: "absolute",
            top: 8,
            left: 8,
            padding: "3px 8px",
            borderRadius: 6,
            background: "rgba(11, 21, 33, 0.85)",
            color: "#f8fafc",
            fontSize: 10,
            fontWeight: 700,
            letterSpacing: "0.04em",
          }}
        >
          FIXED CAM · {hazard.code}
        </span>
        <span
          style={{
            position: "absolute",
            bottom: 8,
            right: 8,
            padding: "2px 8px",
            borderRadius: 6,
            background: badgeColor,
            color: "#fff",
            fontSize: 10,
            fontWeight: 700,
          }}
        >
          {hazard.category}
        </span>
      </div>
      <figcaption style={{ padding: "7px 10px", fontSize: 11, color: "#cbd5e1", background: "#142334" }}>
        Illustrative fixed-camera view · Simulated · {hazard.corridor}
      </figcaption>
    </figure>
  );
}
