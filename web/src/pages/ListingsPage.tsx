import { useState } from "react";
import { useQuery } from "@apollo/client";
import { LISTINGS } from "../gql/listings";
import ListingCard from "../components/ListingCard";
import FilterPanel, { Filters } from "../components/FilterPanel";
import Pagination from "../components/Pagination";

const PAGE = 12;

export default function ListingsPage() {
  const [filter, setFilter] = useState<Filters>({});
  const [offset, setOffset] = useState(0);
  const { data, loading, error } = useQuery(LISTINGS, {
    variables: { first: PAGE, offset, filter, orderBy: "SCRAPED_AT_DESC" },
    fetchPolicy: "cache-and-network",
  });

  const conn = data?.listings;

  return (
    <div className="grid grid-cols-1 md:grid-cols-[260px,1fr] gap-4">
      <aside><FilterPanel value={filter} onChange={f => { setFilter(f); setOffset(0); }} /></aside>
      <section>
        {loading && <div>Завантаження…</div>}
        {error && <div className="text-red-600">{error.message}</div>}
        {conn && (
          <>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
              {conn.nodes.map((l: any) => <ListingCard key={l.id} listing={l} />)}
            </div>
            <Pagination offset={offset} pageSize={PAGE} total={conn.totalCount} hasNext={conn.hasNextPage} onChange={setOffset} />
          </>
        )}
      </section>
    </div>
  );
}
