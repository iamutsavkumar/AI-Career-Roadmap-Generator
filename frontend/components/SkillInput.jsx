import { useState } from 'react'
import { X } from 'lucide-react'

export default function SkillInput({ skills, onChange, placeholder = 'Type a skill and press Enter' }) {
  const [draft, setDraft] = useState('')

  const addSkill = () => {
    const cleaned = draft.trim()
    if (!cleaned) return
    if (skills.some((s) => s.toLowerCase() === cleaned.toLowerCase())) {
      setDraft('')
      return
    }
    onChange([...skills, cleaned])
    setDraft('')
  }

  const removeSkill = (skill) => {
    onChange(skills.filter((s) => s !== skill))
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' || e.key === ',') {
      e.preventDefault()
      addSkill()
    } else if (e.key === 'Backspace' && draft === '' && skills.length > 0) {
      removeSkill(skills[skills.length - 1])
    }
  }

  return (
    <div className="border border-hairline rounded-md p-2.5 bg-white focus-within:border-route/50 transition-colors">
      <div className="flex flex-wrap gap-1.5">
        {skills.map((skill) => (
          <span
            key={skill}
            className="inline-flex items-center gap-1 font-mono text-xs bg-paper-dim border border-hairline text-ink-soft rounded-sm pl-2 pr-1 py-1"
          >
            {skill}
            <button
              type="button"
              onClick={() => removeSkill(skill)}
              aria-label={`Remove ${skill}`}
              className="hover:text-route-dark p-0.5"
            >
              <X size={12} />
            </button>
          </span>
        ))}
        <input
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          onKeyDown={handleKeyDown}
          onBlur={addSkill}
          placeholder={skills.length === 0 ? placeholder : 'Add another…'}
          className="flex-1 min-w-[140px] outline-none text-sm bg-transparent px-1 py-1"
        />
      </div>
    </div>
  )
}
