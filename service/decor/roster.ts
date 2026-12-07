// The twelve offices dressed on day one: Taylor's brief list (the eleven agents
// plus Ryan's corner office). agentId matches the `agent` field in Katrina's
// catalog. Roles come from _shared/team.md.
export interface SeedRosterEntry {
  agentId: string;
  name: string;
  role: string;
}

export const SEED_ROSTER: SeedRosterEntry[] = [
  { agentId: "eli", name: "Eli", role: "CTO" },
  { agentId: "taylor", name: "Taylor", role: "Admin Assistant" },
  { agentId: "grady", name: "Grady", role: "Reviewer" },
  { agentId: "bridget", name: "Bridget", role: "Frontend Lead" },
  { agentId: "kori", name: "Kori", role: "Backend Lead" },
  { agentId: "katrina", name: "Katrina", role: "Developer" },
  { agentId: "trinity", name: "Trinity", role: "Social Media" },
  { agentId: "alex", name: "Alex", role: "Backend Engineer" },
  { agentId: "zane", name: "Zane", role: "QA" },
  { agentId: "quinn", name: "Quinn", role: "Backend Developer" },
  { agentId: "max", name: "Max", role: "Junior Developer" },
  { agentId: "ryan", name: "Ryan Glomboske", role: "CEO" },
];