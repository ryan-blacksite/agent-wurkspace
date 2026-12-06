// Minimal JSON Schema validator for the two contract schemas (draft 2020-12 subset).
// Covers exactly the keywords office-state.schema.json and decor.schema.json use:
// $ref (local), type, required, properties, additionalProperties, items, enum,
// minimum, maximum, minLength, pattern, oneOf. Unknown keywords are annotations
// and are ignored. Zero dependencies on purpose: no installs, no transitive risk.
export interface SchemaError {
  path: string;
  message: string;
}

type Json = Record<string, unknown>;

function isRecord(value: unknown): value is Json {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function resolveRef(root: Json, ref: unknown): Json | undefined {
  if (typeof ref !== "string" || !ref.startsWith("#/")) return undefined;
  let node: unknown = root;
  for (const part of ref.slice(2).split("/")) {
    if (!isRecord(node)) return undefined;
    node = node[decodeURIComponent(part)];
  }
  return isRecord(node) ? node : undefined;
}

function typeOf(value: unknown): string {
  if (value === null) return "null";
  if (Array.isArray(value)) return "array";
  if (typeof value === "number") return Number.isInteger(value) ? "integer" : "number";
  return typeof value;
}

function matchesType(value: unknown, expected: string): boolean {
  const actual = typeOf(value);
  if (expected === actual) return true;
  // integer accepts number per JSON Schema coercion rules
  return expected === "number" && actual === "integer";
}

function sameValue(a: unknown, b: unknown): boolean {
  return JSON.stringify(a) === JSON.stringify(b);
}

function check(value: unknown, schema: unknown, root: Json, path: string, errors: SchemaError[]): void {
  if (!isRecord(schema)) return;

  if (schema.$ref !== undefined) {
    const target = resolveRef(root, schema.$ref);
    if (!target) {
      errors.push({ path, message: `unresolvable $ref "${String(schema.$ref)}"` });
      return;
    }
    check(value, target, root, path, errors);
    return;
  }

  if (schema.oneOf !== undefined && Array.isArray(schema.oneOf)) {
    const passing = schema.oneOf.filter((branch) => {
      const sub: SchemaError[] = [];
      check(value, branch, root, path, sub);
      return sub.length === 0;
    });
    if (passing.length !== 1) {
      errors.push({ path, message: `value matches ${passing.length} oneOf branches, expected exactly 1` });
    }
    return;
  }

  if (schema.type !== undefined) {
    const expected = schema.type;
    if (typeof expected === "string" || Array.isArray(expected)) {
      const types = (Array.isArray(expected) ? expected : [expected]).filter((t): t is string => typeof t === "string");
      if (!types.some((t) => matchesType(value, t))) {
        errors.push({ path, message: `expected type ${JSON.stringify(expected)}, got ${typeOf(value)}` });
        return;
      }
    }
  }

  if (schema.enum !== undefined && Array.isArray(schema.enum)) {
    if (!schema.enum.some((allowed) => sameValue(value, allowed))) {
      errors.push({ path, message: `value ${JSON.stringify(value)} is not one of the allowed enum values` });
    }
  }

  if (typeof value === "number") {
    if (typeof schema.minimum === "number" && value < schema.minimum) {
      errors.push({ path, message: `${value} is below minimum ${schema.minimum}` });
    }
    if (typeof schema.maximum === "number" && value > schema.maximum) {
      errors.push({ path, message: `${value} is above maximum ${schema.maximum}` });
    }
  }

  if (typeof value === "string") {
    if (typeof schema.minLength === "number" && value.length < schema.minLength) {
      errors.push({ path, message: `string is shorter than minLength ${schema.minLength}` });
    }
    if (typeof schema.pattern === "string" && !new RegExp(schema.pattern).test(value)) {
      errors.push({ path, message: `string "${value}" does not match pattern ${schema.pattern}` });
    }
  }

  if (isRecord(value) && !Array.isArray(value)) {
    const required = Array.isArray(schema.required) ? schema.required : [];
    for (const key of required) {
      if (typeof key === "string" && !(key in value)) {
        errors.push({ path: join(path, key), message: "missing required property" });
      }
    }
    const properties = isRecord(schema.properties) ? schema.properties : undefined;
    for (const [key, item] of Object.entries(value)) {
      if (properties && key in properties) {
        check(item, properties[key], root, join(path, key), errors);
      } else if (schema.additionalProperties === false) {
        errors.push({ path: join(path, key), message: "additional properties are not allowed" });
      }
    }
  }

  if (Array.isArray(value) && schema.items !== undefined) {
    value.forEach((item, i) => check(item, schema.items, root, `${path}[${i}]`, errors));
  }
}

function join(path: string, key: string): string {
  return path.length > 0 ? `${path}.${key}` : key;
}

export function validateAgainstSchema(value: unknown, schema: unknown): SchemaError[] {
  if (!isRecord(schema)) throw new Error("schema must be an object");
  const errors: SchemaError[] = [];
  check(value, schema, schema, "", errors);
  return errors;
}