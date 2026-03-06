export function LoadingState({ message }: { message: string }) {
  return (
    <div className="card flex items-center gap-3">
      <div className="h-5 w-5 animate-spin rounded-full border-2 border-slate-300 border-t-teal-600" />
      <p className="text-slate-700">{message}</p>
    </div>
  );
}
