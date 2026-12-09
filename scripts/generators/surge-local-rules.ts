// Subscriber-maintained Surge rules for the global profile, grouped by their insertion point.
export const globalSurgeLocalRules = new Map<string, readonly string[]>([
  ["Cursor / Core", [
    "DOMAIN,api2.cursor.sh,extended-matching",
    "DOMAIN,api3.cursor.sh,extended-matching",
    "DOMAIN-SUFFIX,us12.cursorvm.com,extended-matching"
  ]],
  ["Exa / Core", [
    "DOMAIN,api.exa.ai,extended-matching",
    "DOMAIN,mcp.exa.ai,extended-matching"
  ]]
]);
