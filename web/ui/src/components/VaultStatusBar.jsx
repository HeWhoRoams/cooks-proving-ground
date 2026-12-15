import React, { useState } from 'react';
import { RefreshCw, Settings } from 'lucide-react';

export default function VaultStatusBar({
  vaultStatus,
  onSync,
  onConfigure,
  syncing = false,
}) {
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [gitUrl, setGitUrl] = useState(vaultStatus?.git_url || '');
  const [branch, setBranch] = useState(vaultStatus?.branch || 'main');
  const [localPath, setLocalPath] = useState('');
  const [githubRepo, setGithubRepo] = useState(vaultStatus?.github_repo || '');
  const [githubToken, setGithubToken] = useState('');
  const [saving, setSaving] = useState(false);

  if (!vaultStatus) return null;

  const openModal = () => {
    setGitUrl(vaultStatus.git_url || '');
    setBranch(vaultStatus.branch || 'main');
    setLocalPath(vaultStatus.mode === 'local' ? vaultStatus.vault_root : '');
    setGithubRepo(vaultStatus.github_repo || '');
    setGithubToken('');
    setIsModalOpen(true);
  };

  const handleSaveConfig = async (e) => {
    e.preventDefault();
    setSaving(true);
    try {
      await onConfigure({
        git_url: gitUrl,
        branch: branch || 'main',
        local_path: localPath || null,
        github_repo: githubRepo || null,
        github_token: githubToken || null,
        use_starter: false,
      });
      setIsModalOpen(false);
    } finally {
      setSaving(false);
    }
  };

  const handleSwitchToStarter = async () => {
    setSaving(true);
    try {
      await onConfigure({ use_starter: true });
      setIsModalOpen(false);
    } finally {
      setSaving(false);
    }
  };

  const repoLabel =
    vaultStatus.github_repo ||
    (vaultStatus.mode === 'starter'
      ? 'examples/starter_cookbook'
      : vaultStatus.cookbook_title);

  return (
    <>
      <div className="bg-[#111111] text-stone-300 text-[11px] font-mono border-b border-stone-800">
        <div className="max-w-5xl mx-auto px-4 sm:px-6 py-1.5 flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center space-x-2 truncate">
            <span
              className={`w-2 h-2 rounded-full shrink-0 ${
                vaultStatus.mode === 'starter' ? 'bg-amber-400' : 'bg-emerald-400'
              }`}
            />
            <span className=" uppercase tracking-wider text-stone-400">Vault:</span>
            <span className="text-white font-semibold truncate">{repoLabel}</span>
            {vaultStatus.commit_sha && (
              <span className="text-stone-400 hidden sm:inline">
                ({vaultStatus.branch} @ {vaultStatus.commit_sha})
              </span>
            )}
            {vaultStatus.staged_notes_count > 0 && (
              <span className="bg-amber-500/20 text-amber-300 border border-amber-500/40 px-1.5 py-0.2 rounded text-[10px]">
                {vaultStatus.staged_notes_count} staged issue{vaultStatus.staged_notes_count === 1 ? '' : 's'}
              </span>
            )}
          </div>

          <div className="flex items-center space-x-2">
            <button
              type="button"
              onClick={onSync}
              disabled={syncing}
              className="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-stone-800 hover:bg-stone-700 text-stone-200 border border-stone-700 transition cursor-pointer disabled:opacity-50"
              title="Pull latest recipes from Git & push staged field note issues"
            >
              <RefreshCw size={11} className={syncing ? 'animate-spin' : ''} aria-hidden="true" />
              <span>{syncing ? 'Syncing...' : 'Sync Vault'}</span>
            </button>
            <button
              type="button"
              onClick={openModal}
              className="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-stone-800 hover:bg-[#c8102e] text-stone-200 hover:text-white border border-stone-700 transition cursor-pointer"
              title="Configure Cookbook Git Repository or Local Vault Path"
            >
              <Settings size={11} aria-hidden="true" />
              <span>Repo Source</span>
            </button>
          </div>
        </div>
      </div>

      {isModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-stone-900/60 backdrop-blur-xs">
          <div className="bg-white border border-stone-300 rounded-lg max-w-md w-full p-5 shadow-2xl space-y-4 font-sans">
            <div className="flex items-center justify-between border-b border-stone-200 pb-3">
              <div>
                <div className="text-[10px] font-mono uppercase tracking-widest text-[#c8102e] font-bold">
                  Vault Settings
                </div>
                <h3 className="text-lg font-serif font-bold text-[#111111]">
                  Cookbook Repository Source
                </h3>
              </div>
              <button
                type="button"
                onClick={() => setIsModalOpen(false)}
                className="text-stone-400 hover:text-stone-900 text-sm cursor-pointer"
              >
                ✕
              </button>
            </div>

            <form onSubmit={handleSaveConfig} className="space-y-3 text-xs">
              <div>
                <label className="block font-mono uppercase text-[10px] text-stone-600 font-bold mb-1">
                  Cookbook Git URL (HTTPS or SSH)
                </label>
                <input
                  type="text"
                  value={gitUrl}
                  onChange={(e) => setGitUrl(e.target.value)}
                  placeholder="https://github.com/HeWhoRoams/cooks-proving-ground.git"
                  className="w-full border border-stone-300 rounded px-2.5 py-1.5 font-mono text-xs text-stone-900 focus:border-[#c8102e] outline-none"
                />
              </div>

              <div className="grid grid-cols-2 gap-2">
                <div>
                  <label className="block font-mono uppercase text-[10px] text-stone-600 font-bold mb-1">
                    Branch
                  </label>
                  <input
                    type="text"
                    value={branch}
                    onChange={(e) => setBranch(e.target.value)}
                    placeholder="main"
                    className="w-full border border-stone-300 rounded px-2.5 py-1.5 font-mono text-xs text-stone-900 focus:border-[#c8102e] outline-none"
                  />
                </div>
                <div>
                  <label className="block font-mono uppercase text-[10px] text-stone-600 font-bold mb-1">
                    GitHub Issues Repo
                  </label>
                  <input
                    type="text"
                    value={githubRepo}
                    onChange={(e) => setGithubRepo(e.target.value)}
                    placeholder="owner/cooks-proving-ground"
                    className="w-full border border-stone-300 rounded px-2.5 py-1.5 font-mono text-xs text-stone-900 focus:border-[#c8102e] outline-none"
                  />
                </div>
              </div>

              <div>
                <label className="block font-mono uppercase text-[10px] text-stone-600 font-bold mb-1">
                  Local Cookbook Path (Optional Override)
                </label>
                <input
                  type="text"
                  value={localPath}
                  onChange={(e) => setLocalPath(e.target.value)}
                  placeholder="e.g. ../cooks-proving-ground"
                  className="w-full border border-stone-300 rounded px-2.5 py-1.5 font-mono text-xs text-stone-900 focus:border-[#c8102e] outline-none"
                />
              </div>

              <div>
                <label className="block font-mono uppercase text-[10px] text-stone-600 font-bold mb-1">
                  GitHub Personal Access Token (For Issue Staging)
                </label>
                <input
                  type="password"
                  value={githubToken}
                  onChange={(e) => setGithubToken(e.target.value)}
                  placeholder={
                    vaultStatus.has_github_token
                      ? '•••••••••••••••• (Token configured)'
                      : 'ghp_... (optional, enables live GitHub Issue creation)'
                  }
                  className="w-full border border-stone-300 rounded px-2.5 py-1.5 font-mono text-xs text-stone-900 focus:border-[#c8102e] outline-none"
                />
              </div>

              <div className="pt-2 flex flex-wrap items-center justify-between gap-2 border-t border-stone-200">
                <button
                  type="button"
                  onClick={handleSwitchToStarter}
                  disabled={saving}
                  className="px-3 py-1.5 rounded border border-stone-300 text-stone-600 hover:text-stone-900 font-mono text-[11px] transition cursor-pointer"
                >
                  Load Starter Demo
                </button>

                <div className="flex items-center space-x-2">
                  <button
                    type="button"
                    onClick={() => setIsModalOpen(false)}
                    className="px-3 py-1.5 rounded text-stone-500 hover:text-stone-800 font-medium cursor-pointer"
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    disabled={saving}
                    className="px-4 py-1.5 rounded bg-[#111111] hover:bg-[#c8102e] text-white font-semibold uppercase tracking-wider transition cursor-pointer"
                  >
                    {saving ? 'Connecting...' : 'Mount Cookbook'}
                  </button>
                </div>
              </div>
            </form>
          </div>
        </div>
      )}
    </>
  );
}
