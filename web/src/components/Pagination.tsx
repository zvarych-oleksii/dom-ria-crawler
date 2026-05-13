type Props = {
  offset: number;
  pageSize: number;
  total: number;
  hasNext: boolean;
  onChange: (offset: number) => void;
};

export default function Pagination({ offset, pageSize, total, hasNext, onChange }: Props) {
  const page = Math.floor(offset / pageSize) + 1;
  const totalPages = Math.max(1, Math.ceil(total / pageSize));
  return (
    <div className="flex justify-between items-center mt-4">
      <button disabled={offset === 0} onClick={() => onChange(Math.max(0, offset - pageSize))}
              className="px-3 py-1 border rounded bg-white disabled:opacity-50">Попередня</button>
      <span>Сторінка {page} з {totalPages} ({total} результатів)</span>
      <button disabled={!hasNext} onClick={() => onChange(offset + pageSize)}
              className="px-3 py-1 border rounded bg-white disabled:opacity-50">Наступна</button>
    </div>
  );
}
