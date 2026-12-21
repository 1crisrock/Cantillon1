'use client'

// Banner for tabs published as «experimental» (decision of 20-dic, option b; IMD-43).
// Apps A and C are not part of the validated reference account (Hito A).

import { FlaskConical } from 'lucide-react'
import { RELEASE } from '@/lib/constants/testIds'

export default function ExperimentalBanner({ children }) {
  return (
    <div
      data-testid={RELEASE.experimentalBanner}
      role="note"
      className="flex items-start gap-2 rounded-sm border border-violet-500/40 bg-violet-500/10 px-3 py-2 text-[10px] font-mono leading-relaxed text-violet-200"
    >
      <FlaskConical className="w-3.5 h-3.5 mt-0.5 shrink-0 text-violet-300" aria-hidden="true" />
      <div>
        <span className="font-bold uppercase tracking-wider text-violet-300">Experimental · </span>
        {children}
      </div>
    </div>
  )
}
