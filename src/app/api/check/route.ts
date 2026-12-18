import { NextResponse } from "next/server";
import { ZodError } from "zod";
import { evaluateCompliance, GroundingError } from "@/lib/ai/evaluate";
import { ComplianceCheckInputSchema } from "@/lib/schemas/compliance";

/** POST /api/check — Validate a cosmetic product submission and return a compliance verdict. */
export async function POST(request: Request): Promise<NextResponse> {
  let body: unknown;
  try {
    body = await request.json();
  } catch {
    return NextResponse.json(
      { error: "Invalid JSON request body" },
      { status: 400 }
    );
  }

  const parsed = ComplianceCheckInputSchema.safeParse(body);
  if (!parsed.success) {
    return NextResponse.json(
      {
        error: "Validation failed",
        issues: parsed.error.issues,
      },
      { status: 400 }
    );
  }

  try {
    const verdict = await evaluateCompliance(parsed.data);
    return NextResponse.json(verdict, { status: 200 });
  } catch (error) {
    if (error instanceof ZodError || error instanceof GroundingError) {
      return NextResponse.json(
        { error: "Evaluator output failed schema validation" },
        { status: 502 }
      );
    }
    return NextResponse.json(
      { error: "Internal compliance evaluation error" },
      { status: 500 }
    );
  }
}
