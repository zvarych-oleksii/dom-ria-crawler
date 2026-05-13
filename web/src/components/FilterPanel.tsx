type Props = {
  value: Filters;
  onChange: (v: Filters) => void;
};

export type Filters = {
  city?: string;
  minPrice?: number;
  maxPrice?: number;
  rooms?: number[];
  listingType?: "SALE" | "RENT_LONG" | "RENT_DAILY";
};

export default function FilterPanel({ value, onChange }: Props) {
  return (
    <div className="bg-white p-4 rounded shadow space-y-3">
      <h3 className="font-bold">Фільтри</h3>
      <label className="block">
        <span className="text-sm">Місто</span>
        <select className="w-full border p-2 rounded" value={value.city ?? ""} onChange={e => onChange({ ...value, city: e.target.value || undefined })}>
          <option value="">Будь-яке</option>
          <option>Київ</option><option>Львів</option><option>Одеса</option>
        </select>
      </label>
      <label className="block">
        <span className="text-sm">Тип</span>
        <select className="w-full border p-2 rounded" value={value.listingType ?? ""} onChange={e => onChange({ ...value, listingType: (e.target.value || undefined) as Filters["listingType"] })}>
          <option value="">Будь-який</option>
          <option value="SALE">Продаж</option>
          <option value="RENT_LONG">Довгострокова</option>
          <option value="RENT_DAILY">Подобова</option>
        </select>
      </label>
      <label className="block">
        <span className="text-sm">Ціна від</span>
        <input className="w-full border p-2 rounded" type="number" value={value.minPrice ?? ""} onChange={e => onChange({ ...value, minPrice: e.target.value ? +e.target.value : undefined })} />
      </label>
      <label className="block">
        <span className="text-sm">Ціна до</span>
        <input className="w-full border p-2 rounded" type="number" value={value.maxPrice ?? ""} onChange={e => onChange({ ...value, maxPrice: e.target.value ? +e.target.value : undefined })} />
      </label>
      <div>
        <span className="text-sm">Кімнат</span>
        <div className="flex gap-2 mt-1">
          {[1, 2, 3, 4].map(n => {
            const active = value.rooms?.includes(n);
            return (
              <button key={n} type="button"
                className={`px-3 py-1 border rounded ${active ? "bg-blue-600 text-white" : "bg-white"}`}
                onClick={() => {
                  const cur = value.rooms ?? [];
                  const next = active ? cur.filter(x => x !== n) : [...cur, n];
                  onChange({ ...value, rooms: next.length ? next : undefined });
                }}
              >{n}</button>
            );
          })}
        </div>
      </div>
    </div>
  );
}
