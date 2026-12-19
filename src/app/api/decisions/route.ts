import { NextResponse } from "next/server";
import { buildSnapshot } from "@/lib/decisions/snapshot";
import { DecisionRequestSchema } from "@/lib/decisions/schema";
import {
  appendEvents,
  computeStatuses,
  decide,
  DecisionError,
  loadDecisions,
} from "@/lib/decisions/store";

export const dynamic = "force-dynamic";

/** The decisions page writes files in the project, so it only exists on your own machine. */
function disabled(): NextResponse | undefined {
  if (process.env.NODE_ENV === "production") {
    return NextResponse.json({ error: "Not found" }, { status: 404 });
  }
  return undefined;
}

export async function GET(): Promise<NextResponse> {
  const off = disabled();
  if (off) return off;
  try {
    return NextResponse.json(buildSnapshot());
  } catch (error) {
    return NextResponse.json({ error: error instanceof Error ? error.message : "Could not read decisions" }, { status: 500 });
  }
}

export async function POST(request: Request): Promise<NextResponse> {
  const off = disabled();
  if (off) return off;
  let body: unknown;
  try {
    body = await request.json();
  } catch {
    return NextResponse.json({ error: "Invalid JSON request body" }, { status: 400 });
  }
  const parsed = DecisionRequestSchema.safeParse(body);
  if (!parsed.success) {
    return NextResponse.json({ error: parsed.error.issues.map((i) => i.message).join("; ") }, { status: 400 });
  }
  try {
    const statuses = computeStatuses(loadDecisions());
    appendEvents(decide(parsed.data, statuses));
    return NextResponse.json(buildSnapshot());
  } catch (error) {
    if (error instanceof DecisionError) return NextResponse.json({ error: error.message }, { status: 400 });
    return NextResponse.json({ error: "Could not save the decision" }, { status: 500 });
  }
}
