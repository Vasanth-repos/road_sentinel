import { z } from "zod";

const distribution = z.object({
  samples: z.number().int().nonnegative(), median: z.number().nullable(), p85: z.number().nullable(),
  above: z.number(), within: z.number(), uncertain: z.number(),
});
export const corridorSchema = z.object({
  synthetic: z.literal(true), corridor: z.literal("village-east-v1"),
  evaluated_at: z.string().datetime({offset:true}),
  board: z.object({
    synthetic: z.literal(true), message: z.string().regex(/^(?:SLOW DOWN|SPEED LIMIT \d+|\d+  \|  LIMIT \d+|)$/),
    mode: z.enum(["blank","individual_feedback","warning","static_fallback","generic_reminder"]),
    reason_codes: z.array(z.string()), valid_until: z.string().datetime({offset:true}),
  }),
  stations: z.array(z.object({site:z.string(),before:distribution,after:distribution})),
  review: z.string(),
});

export type Corridor = z.infer<typeof corridorSchema>;

export function displayMs(result: Corridor, latency: number) {
  const ttl = Date.parse(result.board.valid_until) - Date.parse(result.evaluated_at);
  return result.board.mode === "blank" ? 0 : Math.max(0, Math.min(8000, ttl) - latency);
}
