import React, { useState, useEffect, useRef } from 'react';
import { FileText, FlaskConical, Mic, MicOff } from 'lucide-react';

const COMMON_TAGS = [
  { id: 'heat', label: 'Heat Level' },
  { id: 'timing', label: 'Timing' },
  { id: 'seasoning', label: 'Seasoning' },
  { id: 'acid', label: 'Acid / Tang' },
  { id: 'texture', label: 'Moisture / Texture' },
  { id: 'idea', label: 'Tweak Idea' },
];

export default function FieldNotesDrawer({
  isOpen,
  onClose,
  dishSlug,
  dishTitle,
  activeVariant,
  totalSteps = 0,
  targetStep,
  setTargetStep,
}) {
  const [notes, setNotes] = useState([]);
  const [loading, setLoading] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [syncingIssues, setSyncingIssues] = useState(false);
  const [successMsg, setSuccessMsg] = useState('');
  const [errorMsg, setErrorMsg] = useState('');

  // Form State
  const [noteText, setNoteText] = useState('');
  const [selectedTags, setSelectedTags] = useState([]);
  const [isListening, setIsListening] = useState(false);
  const [speechSupported, setSpeechSupported] = useState(false);

  const recognitionRef = useRef(null);
  const textareaRef = useRef(null);

  // Initialize Speech Recognition
  useEffect(() => {
    const SpeechRecognition =
      window.SpeechRecognition || window.webkitSpeechRecognition;
    if (SpeechRecognition) {
      setSpeechSupported(true);
      const rec = new SpeechRecognition();
      rec.continuous = true;
      rec.interimResults = true;
      rec.lang = 'en-US';

      rec.onresult = (event) => {
        let finalTranscript = '';

        for (let i = event.resultIndex; i < event.results.length; ++i) {
          if (event.results[i].isFinal) {
            finalTranscript += event.results[i][0].transcript + ' ';
          }
        }

        if (finalTranscript) {
          setNoteText((prev) =>
            prev ? prev.trim() + ' ' + finalTranscript.trim() : finalTranscript.trim()
          );
        }
      };

      rec.onerror = (event) => {
        console.warn('[SpeechRecognition] error:', event.error);
        setIsListening(false);
      };

      rec.onend = () => {
        setIsListening(false);
      };

      recognitionRef.current = rec;
    } else {
      setSpeechSupported(false);
    }
  }, []);

  const loadNotes = () => {
    if (!dishSlug) return;
    setLoading(true);
    fetch(`/api/dishes/${dishSlug}/notes`)
      .then((res) => {
        if (!res.ok) throw new Error('Failed to load notes');
        return res.json();
      })
      .then((data) => {
        setNotes(data.notes || []);
        setLoading(false);
      })
      .catch((err) => {
        console.error(err);
        setLoading(false);
      });
  };

  // Fetch Notes on dish change or drawer open
  useEffect(() => {
    if (isOpen && dishSlug) {
      loadNotes();
    }
  }, [dishSlug, isOpen]);

  // Load draft from localStorage on dish change
  useEffect(() => {
    if (dishSlug) {
      const draft = localStorage.getItem(`cp_draft_${dishSlug}`);
      if (draft) setNoteText(draft);
    }
  }, [dishSlug]);

  // Auto-save draft
  const handleTextChange = (e) => {
    const text = e.target.value;
    setNoteText(text);
    if (dishSlug) {
      localStorage.setItem(`cp_draft_${dishSlug}`, text);
    }
  };

  const toggleListening = () => {
    if (!recognitionRef.current) return;
    if (isListening) {
      recognitionRef.current.stop();
      setIsListening(false);
    } else {
      try {
        recognitionRef.current.start();
        setIsListening(true);
        setErrorMsg('');
      } catch (err) {
        console.error('Recognition start error:', err);
      }
    }
  };

  const toggleTag = (tagId) => {
    setSelectedTags((prev) =>
      prev.includes(tagId) ? prev.filter((t) => t !== tagId) : [...prev, tagId]
    );
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!noteText.trim() || submitting) return;

    if (isListening && recognitionRef.current) {
      recognitionRef.current.stop();
      setIsListening(false);
    }

    setSubmitting(true);
    setErrorMsg('');
    setSuccessMsg('');

    try {
      const res = await fetch(`/api/dishes/${dishSlug}/notes`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          variant: activeVariant || 'baseline',
          step_number: targetStep !== null ? Number(targetStep) : null,
          tags: selectedTags,
          text: noteText.trim(),
          author: 'Field Cook',
          create_issue: true,
        }),
      });

      if (!res.ok) {
        const errData = await res.json();
        throw new Error(errData.detail || 'Could not save note');
      }

      const createdNote = await res.json();
      setNotes((prev) => [createdNote, ...prev]);
      setNoteText('');
      setSelectedTags([]);
      if (dishSlug) {
        localStorage.removeItem(`cp_draft_${dishSlug}`);
      }

      if (createdNote.issue_number) {
        setSuccessMsg(`✓ Staged as GitHub Issue #${createdNote.issue_number} for ${createdNote.target_file}!`);
      } else {
        setSuccessMsg(`✓ Staged for ${createdNote.target_file || `recipes/${dishSlug}/${activeVariant}.md`}!`);
      }
      setTimeout(() => setSuccessMsg(''), 5000);
    } catch (err) {
      setErrorMsg(err.message || 'Failed to save note');
    } finally {
      setSubmitting(false);
    }
  };

  const handlePushStagedIssues = async () => {
    if (!dishSlug || syncingIssues) return;
    setSyncingIssues(true);
    setErrorMsg('');
    setSuccessMsg('');
    try {
      const res = await fetch(`/api/dishes/${dishSlug}/notes/sync-issues`, {
        method: 'POST',
      });
      const data = await res.json();
      if (!data.success) {
        setErrorMsg(data.message || 'Could not push issues to GitHub');
      } else {
        setSuccessMsg(`✓ ${data.message}`);
        loadNotes();
      }
    } catch (err) {
      setErrorMsg(err.message || 'Failed to push staged notes to GitHub Issues');
    } finally {
      setSyncingIssues(false);
    }
  };

  if (!isOpen) return null;

  const stagedCount = notes.filter((n) => !n.issue_number).length;
  const activeTargetFile = `recipes/${dishSlug}/${activeVariant || 'baseline'}.md`;

  return (
    <div className="fixed inset-0 z-50 overflow-hidden flex justify-end">
      {/* Dimmed Backdrop */}
      <div
        className="fixed inset-0 bg-stone-900/40 backdrop-blur-xs transition-opacity"
        onClick={onClose}
      />

      {/* Slide-out Drawer Panel */}
      <div className="relative w-full max-w-lg bg-[#fbfaf8] border-l border-[#e6e4df] shadow-2xl flex flex-col h-full z-50">
        {/* Header */}
        <div className="p-4 sm:p-5 bg-white border-b border-[#e6e4df] flex items-center justify-between">
          <div>
            <div className="text-[10px] font-mono uppercase tracking-widest text-[#c8102e] font-bold">
              Recipe Issue Stager &amp; Field Log
            </div>
            <h2 className="text-lg sm:text-xl font-serif font-black text-[#111111] leading-tight">
              Field Notebook
            </h2>
            <div className="text-xs text-stone-500 font-sans truncate max-w-xs sm:max-w-sm">
              Target: <code className="font-mono text-[#111111] font-semibold bg-stone-100 px-1.5 py-0.5 rounded">{activeTargetFile}</code>
            </div>
          </div>

          <button
            onClick={onClose}
            className="w-8 h-8 rounded-full border border-stone-200 hover:border-stone-400 text-stone-500 hover:text-stone-900 flex items-center justify-center transition cursor-pointer"
            title="Close Drawer (Esc)"
          >
            ✕
          </button>
        </div>

        {/* Content Body */}
        <div className="flex-1 overflow-y-auto p-4 sm:p-5 space-y-6">
          {/* New Note Composer Form */}
          <form
            onSubmit={handleSubmit}
            className="bg-white border border-[#e6e4df] rounded-lg p-4 shadow-2xs space-y-3"
          >
            <div className="flex items-center justify-between">
              <label className="text-xs font-mono uppercase font-bold text-stone-700 tracking-wider">
                Stage Recipe Issue / Note
              </label>

              {/* Step Target Selector */}
              <select
                value={targetStep === null ? '' : targetStep}
                onChange={(e) =>
                  setTargetStep(e.target.value === '' ? null : Number(e.target.value))
                }
                className="text-xs bg-[#fbfaf8] border border-stone-300 rounded px-2 py-1 font-mono text-stone-700 focus:border-[#c8102e] outline-none"
              >
                <option value="">General Recipe Note</option>
                {Array.from({ length: totalSteps }, (_, i) => (
                  <option key={i + 1} value={i + 1}>
                    Target: Step {i + 1}
                  </option>
                ))}
              </select>
            </div>

            {/* Note Text Area */}
            <div className="relative">
              <textarea
                ref={textareaRef}
                value={noteText}
                onChange={handleTextChange}
                rows={3}
                placeholder="Log cook times, heat adjustments, seasoning tweaks, or what to change next time..."
                className="w-full bg-[#fbfaf8] border border-stone-300 rounded-md p-3 text-sm font-serif text-[#111111] placeholder:text-stone-400 focus:border-[#c8102e] focus:bg-white outline-none transition"
              />

              {/* Dictation Status Bar */}
              {isListening && (
                <div className="absolute top-2 right-2 flex items-center space-x-1.5 bg-red-50 text-red-600 px-2 py-0.5 rounded text-[11px] font-mono border border-red-200 animate-pulse">
                  <span className="w-2 h-2 rounded-full bg-red-600 animate-ping" />
                  <span>Listening live...</span>
                </div>
              )}
            </div>

            {/* Quick Tag Chips */}
            <div>
              <div className="text-[10px] font-mono text-stone-400 uppercase tracking-wider mb-1.5">
                Issue Labels / Tags:
              </div>
              <div className="flex flex-wrap gap-1.5">
                {COMMON_TAGS.map((tag) => {
                  const active = selectedTags.includes(tag.id);
                  return (
                    <button
                      key={tag.id}
                      type="button"
                      onClick={() => toggleTag(tag.id)}
                      className={`text-xs px-2.5 py-1 rounded-full font-sans transition border cursor-pointer ${
                        active
                          ? 'bg-[#c8102e] text-white border-[#c8102e]'
                          : 'bg-[#fbfaf8] text-stone-600 border-stone-200 hover:border-stone-400'
                      }`}
                    >
                      {tag.label}
                    </button>
                  );
                })}
              </div>
            </div>

            {/* Controls Bar: Dictate & Submit */}
            <div className="pt-2 flex items-center justify-between border-t border-stone-100 gap-2">
              {/* Hands-Free Voice Dictation Button */}
              {speechSupported ? (
                <button
                  type="button"
                  onClick={toggleListening}
                  className={`flex items-center space-x-1.5 px-3 py-2 rounded text-xs font-mono font-medium transition border cursor-pointer ${
                    isListening
                      ? 'bg-red-600 text-white border-red-600 shadow-sm'
                      : 'bg-white text-stone-700 border-stone-300 hover:border-red-500 hover:text-red-600'
                  }`}
                  title="Hands-free kitchen voice dictation via Web Speech API"
                >
                  {isListening ? <MicOff size={13} aria-hidden="true" /> : <Mic size={13} aria-hidden="true" />}
                  <span>{isListening ? 'Stop Mic' : 'Voice Dictate'}</span>
                </button>
              ) : (
                <span className="text-[11px] font-mono text-stone-400">
                  (Voice input unsupported on this browser)
                </span>
              )}

              {/* Save Button */}
              <button
                type="submit"
                disabled={!noteText.trim() || submitting}
                className={`px-4 py-2 rounded text-xs font-serif font-bold uppercase tracking-wider transition cursor-pointer ${
                  !noteText.trim() || submitting
                    ? 'bg-stone-200 text-stone-400 cursor-not-allowed'
                    : 'bg-[#111111] hover:bg-[#c8102e] text-white shadow-xs'
                }`}
              >
                {submitting ? 'Staging...' : 'Stage Recipe Issue'}
              </button>
            </div>

            {/* Notification messages */}
            {successMsg && (
              <div className="text-xs text-emerald-700 bg-emerald-50 border border-emerald-200 px-3 py-1.5 rounded font-mono">
                {successMsg}
              </div>
            )}
            {errorMsg && (
              <div className="text-xs text-red-700 bg-red-50 border border-red-200 px-3 py-1.5 rounded font-mono">
                {errorMsg}
              </div>
            )}
          </form>

          {/* Historical Logged Field Notes */}
          <div className="space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-stone-200 pb-2">
              <h3 className="text-xs font-mono uppercase tracking-widest text-stone-500 font-bold">
                Staged Issues &amp; Trials ({notes.length})
              </h3>

              {stagedCount > 0 && (
                <button
                  type="button"
                  onClick={handlePushStagedIssues}
                  disabled={syncingIssues}
                  className="text-[11px] font-mono font-semibold bg-stone-900 hover:bg-[#c8102e] text-white px-2.5 py-1 rounded transition cursor-pointer disabled:opacity-50"
                  title="Create GitHub Issues on the Cookbook repository for all locally staged notes"
                >
                  {syncingIssues ? 'Pushing...' : `↑ Push ${stagedCount} Staged to GitHub Issues`}
                </button>
              )}
            </div>

            {loading ? (
              <div className="text-xs font-mono text-stone-400 py-6 text-center">
                Loading trial records...
              </div>
            ) : notes.length === 0 ? (
              <div className="text-center py-8 px-4 bg-white border border-dashed border-stone-200 rounded-lg">
                <FlaskConical size={22} className="mx-auto mb-2 text-stone-400" aria-hidden="true" />
                <div className="text-xs font-serif font-semibold text-stone-700">
                  No field notes yet
                </div>
                <div className="text-[11px] text-stone-400 font-sans mt-1 max-w-xs mx-auto">
                  Record what happens while cooking. Notes target this recipe file and can be pushed as GitHub Issues.
                </div>
              </div>
            ) : (
              <div className="space-y-3">
                {notes.map((n) => {
                  const fileTarget = n.target_file || `recipes/${dishSlug}/${n.variant}.md`;
                  return (
                    <div
                      key={n.id || n.timestamp}
                      className="bg-white border border-[#e6e4df] rounded-lg p-3.5 shadow-2xs space-y-2"
                    >
                      {/* Note Meta Bar */}
                      <div className="flex flex-wrap items-center justify-between gap-1 text-[11px] font-mono border-b border-stone-100 pb-1.5">
                        <div className="flex items-center space-x-1.5">
                          <span className="bg-stone-100 text-stone-700 px-1.5 py-0.5 rounded font-bold">
                            #{n.id || 'log'}
                          </span>
                          <span className="text-stone-400">{n.timestamp}</span>
                        </div>

                        <div className="flex items-center space-x-1.5">
                          {n.issue_number && n.issue_url ? (
                            <a
                              href={n.issue_url}
                              target="_blank"
                              rel="noreferrer"
                              className="bg-emerald-50 text-emerald-800 border border-emerald-200 hover:bg-emerald-100 px-1.5 py-0.5 rounded font-bold transition"
                              title="View Issue on GitHub"
                            >
                              Issue #{n.issue_number} ↗
                            </a>
                          ) : (
                            <span
                              className="bg-amber-50 text-amber-800 border border-amber-200 px-1.5 py-0.5 rounded font-medium"
                              title="Staged locally, ready to push to GitHub Issues"
                            >
                              Staged
                            </span>
                          )}
                          {n.step_number && (
                            <span className="bg-stone-100 text-stone-800 border border-stone-200 px-1.5 py-0.5 rounded font-bold">
                              Step {n.step_number}
                            </span>
                          )}
                        </div>
                      </div>

                      {/* Target Recipe File Path */}
                      <div className="text-[11px] font-mono text-stone-500 flex items-center justify-between">
                        <span className="inline-flex items-center gap-1">
                          <FileText size={11} aria-hidden="true" />
                          <span>{fileTarget}</span>
                        </span>
                        <span className="text-[#c8102e] font-semibold">{n.variant}</span>
                      </div>

                      {/* Note Body Text */}
                      <p className="text-xs sm:text-sm font-serif text-[#222222] whitespace-pre-wrap leading-relaxed">
                        {n.text}
                      </p>

                      {/* Note Tags */}
                      {n.tags && n.tags.length > 0 && (
                        <div className="flex flex-wrap gap-1 pt-1">
                          {n.tags.map((t, idx) => (
                            <span
                              key={idx}
                              className="text-[10px] font-sans text-stone-500 bg-stone-100 px-2 py-0.5 rounded-full"
                            >
                              #{t}
                            </span>
                          ))}
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        </div>

        {/* Footer info bar */}
        <div className="p-3 bg-[#f5f3ef] border-t border-[#e6e4df] text-[11px] font-mono text-stone-500 flex items-center justify-between">
          <span>AutoMise Issue Pipeline</span>
          <span className="text-emerald-700 font-bold">
            ● {stagedCount > 0 ? `${stagedCount} Staged Locally` : 'All Issues Synced'}
          </span>
        </div>
      </div>
    </div>
  );
}
