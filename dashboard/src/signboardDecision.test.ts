import { describe, expect, it } from "vitest";
import { corridorSchema, displayMs } from "./signboardDecision";

const sample = corridorSchema.parse({
  corridor:"village-east-v1", synthetic:true, evaluated_at:"2026-12-20T10:00:00Z",
  board:{mode:"warning",message:"SLOW DOWN",synthetic:true,valid_until:"2026-12-20T10:00:08Z",reason_codes:[]},
  stations:[],review:""
});

describe("signboard response",()=>{
  it("subtracts network latency",()=>expect(displayMs(sample,300)).toBe(7700));
  it("suppresses delayed replies",()=>expect(displayMs(sample,9000)).toBe(0));
  it("rejects non-demo messages",()=>expect(corridorSchema.safeParse({...sample,synthetic:false}).success).toBe(false));
  it("rejects arbitrary text",()=>expect(corridorSchema.safeParse({...sample,board:{...sample.board,message:"GO"}}).success).toBe(false));
});
