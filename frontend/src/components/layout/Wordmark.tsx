export function Wordmark() {
  return (
    <div className="flex min-w-0 items-center gap-2.5">
      <div className="grid flex-none grid-cols-2 gap-[2px]" aria-hidden="true">
        <span className="h-[6px] w-[6px] rounded-[1px] bg-sky" />
        <span className="h-[6px] w-[6px] rounded-[1px] bg-mint" />
        <span className="h-[6px] w-[6px] rounded-[1px] bg-yellow" />
        <span className="h-[6px] w-[6px] rounded-[1px] bg-pink" />
      </div>
      <div className="min-w-0 leading-tight">
        <div className="truncate text-[13px] font-semibold tracking-[-0.01em] text-text sm:hidden">
          NLP Studio
        </div>
        <div className="hidden min-w-0 leading-tight sm:block">
          <div className="truncate text-[13px] font-semibold tracking-[-0.01em] text-text">
            NLP Preprocessing Studio
          </div>
          <div className="label hidden sm:block">Persian + English · classical NLP lab</div>
        </div>
      </div>
    </div>
  );
}
