import ApiStatus from "@/components/ApiStatus";

export default function Home() {
  return (
    <main>
      <h1>
        AinTrace <span lang="ne">ऐन</span>
      </h1>
      <p className="lead">
        See what a Nepali Act said on any date, and where each change came from.
      </p>
      <ApiStatus />
      <p className="note">
        This is a research project, not legal advice. The Nepal Gazette is the authoritative source.
      </p>
    </main>
  );
}
