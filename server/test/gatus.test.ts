import { describe, expect, it } from "vitest";

import { GatusAdapter } from "../src/gatus";
import type { JsonHttpClient } from "../src/http";
import { UpstreamError } from "../src/http";
import { catalogFixture, gatusEndpoint } from "./fixtures";

function adapterForResults(
  source: "gatus-internal" | "gatus-public-path",
  results: readonly Record<string, unknown>[],
  additionalEndpoints: readonly object[] = []
): GatusAdapter {
  const probeId = source === "gatus-internal" ? "cpq-demo-ready-internal" : "cpq-demo-ready-external";
  const client: JsonHttpClient = {
    async getJson(): Promise<unknown> {
      return [{ name: probeId, group: "cpq-demo", enabled: true, results }, ...additionalEndpoints];
    }
  };
  return new GatusAdapter(source, "http://gatus/api", "/tools/gatus/", client, 180);
}

describe("Gatus health adapter", () => {
  it("preserves the latest source timestamp and normalizes status", async () => {
    const client: JsonHttpClient = {
      async getJson(): Promise<unknown> {
        return [gatusEndpoint("cpq-demo-ready-internal", "cpq-demo", true, "2026-08-13T00:30:00Z")];
      }
    };
    const adapter = new GatusAdapter("gatus-internal", "http://gatus/api/v1/endpoints/statuses", "/tools/gatus-internal/", client, 180);

    const result = await adapter.collect(catalogFixture, new Date("2026-08-13T00:31:00Z"));

    expect(result.observations).toContainEqual(expect.objectContaining({
      probeId: "cpq-demo-ready-internal",
      state: "healthy",
      checkedAt: "2026-08-13T00:30:00.000Z",
      latencyMs: 2.5
    }));
    expect(result.observedAt).toBe("2026-08-13T00:30:00.000Z");
  });

  it("never reports stale, paused, or missing results as healthy", async () => {
    const client: JsonHttpClient = {
      async getJson(): Promise<unknown> {
        return [
          gatusEndpoint("cpq-demo-ready-internal", "cpq-demo", true, "2026-08-13T00:20:00Z"),
          { name: "mailpit-api-internal", group: "mailpit", enabled: false, results: [] }
        ];
      }
    };
    const adapter = new GatusAdapter("gatus-internal", "http://gatus/api", "/tools/gatus-internal/", client, 180);

    const result = await adapter.collect(catalogFixture, new Date("2026-08-13T00:31:00Z"));

    expect(result.observations.find((item) => item.probeId === "cpq-demo-ready-internal")?.state).toBe("stale");
    expect(result.observations.find((item) => item.probeId === "mailpit-api-internal")?.state).toBe("paused");
  });

  it("maps malformed payloads and timeouts to explicit redacted errors", async () => {
    const malformed: JsonHttpClient = { async getJson(): Promise<unknown> { return { not: "an array" }; } };
    const timedOut: JsonHttpClient = {
      async getJson(): Promise<unknown> {
        throw new UpstreamError("timeout", "request timed out; Authorization: Bearer super-secret");
      }
    };

    await expect(new GatusAdapter("gatus-internal", "http://gatus/api", "/tools/gatus-internal/", malformed, 180).collect(catalogFixture, new Date())).rejects.toThrow("malformed");
    await expect(new GatusAdapter("gatus-internal", "http://gatus/api", "/tools/gatus-internal/", timedOut, 180).collect(catalogFixture, new Date())).rejects.toThrow("[REDACTED]");
  });

  it("uses the newest public-path result and retains a failing observation", async () => {
    const client: JsonHttpClient = { async getJson(): Promise<unknown> {
      const endpoint = gatusEndpoint("cpq-demo-ready-external", "cpq-demo", false, "2026-08-13T00:30:00Z") as { results: object[] };
      endpoint.results.push({ status: 200, duration: 1_000_000, success: true, timestamp: "2026-08-13T00:20:00Z" });
      return [endpoint];
    } };
    const adapter = new GatusAdapter("gatus-public-path", "http://gatus/api", "/tools/gatus-public-path/", client, 180);

    const result = await adapter.collect(catalogFixture, new Date("2026-08-13T00:31:00Z"));

    expect(result.source).toBe("gatus-public-path");
    expect(result.observations[0]).toMatchObject({ state: "failing", statusCode: 503 });
  });

  it("reports enabled endpoints without results as unknown and rejects invalid stale thresholds", async () => {
    const client: JsonHttpClient = { async getJson(): Promise<unknown> {
      return [{ name: "mailpit-api-internal", group: "mailpit", enabled: true, results: [] }];
    } };
    const adapter = new GatusAdapter("gatus-internal", "http://gatus/api", "/tools/gatus-internal/", client, 180);
    const result = await adapter.collect(catalogFixture, new Date());
    expect(result.observations.every((observation) => observation.state === "unknown")).toBe(true);
    expect(() => new GatusAdapter("gatus-internal", "http://gatus/api", "/", client, 0)).toThrow("positive");
  });

  it.each(["gatus-internal", "gatus-public-path"] as const)("accepts old no-response failure history in %s without hiding current healthy evidence", async (source) => {
    const adapter = adapterForResults(source, [
      { status: 200, duration: 2_500_000, success: true, timestamp: "2026-08-13T00:30:00Z" },
      { duration: 5_000_000, success: false, timestamp: "2026-08-13T00:29:00Z" }
    ], [gatusEndpoint("mailpit-api-internal", "mailpit", true, "2026-08-13T00:30:00Z")]);

    const result = await adapter.collect(catalogFixture, new Date("2026-08-13T00:31:00Z"));

    expect(result.observations).toContainEqual(expect.objectContaining({ serviceId: "cpq-demo", state: "healthy", statusCode: 200 }));
    expect(result.observedAt).toBe("2026-08-13T00:30:00.000Z");
    if (source === "gatus-internal") {
      expect(result.observations).toContainEqual(expect.objectContaining({ serviceId: "mailpit", state: "healthy", statusCode: 200 }));
    }
  });

  it.each(["gatus-internal", "gatus-public-path"] as const)("keeps the newest no-response failure in %s failing with no HTTP status", async (source) => {
    const adapter = adapterForResults(source, [
      { duration: 0, success: false, timestamp: "2026-08-13T00:30:00Z" },
      { status: 200, duration: 1_000_000, success: true, timestamp: "2026-08-13T00:29:00Z" }
    ]);

    const result = await adapter.collect(catalogFixture, new Date("2026-08-13T00:31:00Z"));

    expect(result.observations).toContainEqual(expect.objectContaining({
      serviceId: "cpq-demo", state: "failing", statusCode: null, latencyMs: 0,
      checkedAt: "2026-08-13T00:30:00.000Z"
    }));
  });

  it("normalizes explicit zero status on failed results and preserves stale evidence", async () => {
    const adapter = adapterForResults("gatus-internal", [
      { status: 0, duration: 5_000_000, success: false, timestamp: "2026-08-13T00:20:00Z" }
    ]);

    const result = await adapter.collect(catalogFixture, new Date("2026-08-13T00:31:00Z"));

    expect(result.observations).toContainEqual(expect.objectContaining({ state: "stale", statusCode: null, latencyMs: 5 }));
  });

  it.each([1, 99, 404, 503, 799, 999])("preserves Gatus configured success for serialized HTTP status %s", async (status) => {
    const adapter = adapterForResults("gatus-internal", [
      { status, duration: 1_000_000, success: true, timestamp: "2026-08-13T00:30:00Z" }
    ]);

    const result = await adapter.collect(catalogFixture, new Date("2026-08-13T00:31:00Z"));

    expect(result.observations).toContainEqual(expect.objectContaining({ state: "healthy", statusCode: status }));
  });

  it.each([
    { duration: 1, success: true, timestamp: "2026-08-13T00:29:00Z" },
    { status: 0, duration: 1, success: true, timestamp: "2026-08-13T00:29:00Z" },
    ...[null, undefined, "200", {}, NaN, Infinity, -1, 1000, 200.5].map((status) => ({ status, duration: 1, success: false, timestamp: "2026-08-13T00:29:00Z" })),
    { status: 503, success: false, timestamp: "2026-08-13T00:29:00Z" },
    ...[null, "1", NaN, Infinity, -1, 0.5].map((duration) => ({ status: 503, duration, success: false, timestamp: "2026-08-13T00:29:00Z" })),
    { status: 503, duration: 1, success: "false", timestamp: "2026-08-13T00:29:00Z" },
    { status: 503, duration: 1, success: false, timestamp: 3 },
    { status: 503, duration: 1, success: false, timestamp: "not-a-date" }
  ])("still rejects malformed or contradictory old history %# instead of selecting newer healthy data", async (malformed) => {
    const adapter = adapterForResults("gatus-internal", [
      malformed,
      { status: 200, duration: 1, success: true, timestamp: "2026-08-13T00:30:00Z" }
    ]);

    await expect(adapter.collect(catalogFixture, new Date("2026-08-13T00:31:00Z"))).rejects.toThrow(/malformed|invalid timestamp/);
  });

  it.each([
    [null, "endpoint"],
    [{ name: 3, group: "bad", results: [] }, "endpoint"],
    [{ name: "probe", group: "bad", results: [null] }, "result"],
    [{ name: "probe", group: "bad", results: [{ status: 200, duration: 1, success: true, timestamp: 3 }] }, "result"],
    [{ name: "probe", group: "bad", results: [{ status: 200, duration: 1, success: true, timestamp: "not-a-date" }] }, "timestamp"]
  ])("rejects malformed Gatus endpoint payload %#", async (endpoint, message) => {
    const client: JsonHttpClient = { async getJson(): Promise<unknown> { return [endpoint]; } };
    await expect(new GatusAdapter("gatus-internal", "http://gatus/api", "/", client, 180).collect(catalogFixture)).rejects.toThrow(message);
  });
});
