export function conforms(value, rule, root) {
  if (rule.$ref) {
    const path = rule.$ref.slice(2).split("/").map((part) => part.replaceAll("~1", "/").replaceAll("~0", "~"));
    return conforms(value, path.reduce((current, key) => current[key], root), root);
  }
  if (rule.oneOf) return rule.oneOf.filter((candidate) => conforms(value, candidate, root)).length === 1;
  if (rule.type) {
    const types = Array.isArray(rule.type) ? rule.type : [rule.type];
    const actual = value === null ? "null" : Array.isArray(value) ? "array" : Number.isInteger(value) ? (typeof value === "number" ? "integer" : typeof value) : typeof value;
    if (!types.includes(actual) && !(actual === "integer" && types.includes("number"))) return false;
  }
  if (rule.enum && !rule.enum.includes(value)) return false;
  if (typeof value === "number" && ((rule.minimum !== undefined && value < rule.minimum) || (rule.maximum !== undefined && value > rule.maximum))) return false;
  if (typeof value === "string") {
    if (rule.minLength !== undefined && value.length < rule.minLength) return false;
    if (rule.pattern && !new RegExp(rule.pattern).test(value)) return false;
    if (rule.format === "date-time" && !Number.isFinite(Date.parse(value))) return false;
    if (rule.format === "uri-reference") { try { new globalThis.URL(value, "https://schema.invalid"); } catch { return false; } }
  }
  if (Array.isArray(value)) {
    if (rule.minItems !== undefined && value.length < rule.minItems) return false;
    if (rule.maxItems !== undefined && value.length > rule.maxItems) return false;
    if (rule.items && value.some((item) => !conforms(item, rule.items, root))) return false;
  }
  if (value && typeof value === "object" && !Array.isArray(value)) {
    if ((rule.required ?? []).some((key) => !(key in value))) return false;
    for (const [key, child] of Object.entries(value)) {
      if (rule.properties?.[key]) { if (!conforms(child, rule.properties[key], root)) return false; }
      else if (rule.additionalProperties === false) return false;
    }
  }
  return true;
}
