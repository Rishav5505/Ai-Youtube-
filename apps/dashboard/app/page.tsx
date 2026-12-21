'use client'

export default function Home() {
  return (
    <main className="min-h-screen bg-brand-darker text-white">
      {/* Header */}
      <header className="border-b border-gray-700 bg-brand-dark/50 backdrop-blur">
        <div className="mx-auto max-w-7xl px-6 py-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold gradient-brand bg-clip-text text-transparent">
                ToonNova AI Studio
              </h1>
              <p className="text-gray-400">Little Stories. Big Adventures.</p>
            </div>
            <div className="text-right">
              <p className="text-sm text-gray-400">Phase 1: Foundation</p>
              <p className="text-xs text-gray-500">Development Build</p>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <div className="mx-auto max-w-7xl px-6 py-12">
        <div className="grid grid-cols-1 gap-8 md:grid-cols-2 lg:grid-cols-3">
          {/* Status Card */}
          <div className="rounded-lg border border-gray-700 bg-brand-dark p-6">
            <h2 className="mb-4 text-xl font-semibold text-brand-cyan">System Status</h2>
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-gray-400">API Service</span>
                <span className="inline-block h-3 w-3 rounded-full bg-green-500"></span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-gray-400">Database</span>
                <span className="inline-block h-3 w-3 rounded-full bg-green-500"></span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-gray-400">Cache (Redis)</span>
                <span className="inline-block h-3 w-3 rounded-full bg-yellow-500"></span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-gray-400">Worker Service</span>
                <span className="inline-block h-3 w-3 rounded-full bg-yellow-500"></span>
              </div>
            </div>
          </div>

          {/* Quick Stats */}
          <div className="rounded-lg border border-gray-700 bg-brand-dark p-6">
            <h2 className="mb-4 text-xl font-semibold text-brand-purple">Quick Stats</h2>
            <div className="space-y-3">
              <div>
                <p className="text-gray-400">Episodes Generated</p>
                <p className="text-3xl font-bold">0</p>
              </div>
              <div>
                <p className="text-gray-400">Published</p>
                <p className="text-3xl font-bold">0</p>
              </div>
            </div>
          </div>

          {/* Budget Status */}
          <div className="rounded-lg border border-gray-700 bg-brand-dark p-6">
            <h2 className="mb-4 text-xl font-semibold text-brand-accent">Budget Control</h2>
            <div className="space-y-3">
              <div>
                <p className="text-gray-400">Daily Limit</p>
                <p className="text-2xl font-bold">$0.00</p>
                <p className="text-xs text-gray-500">(Disabled by default)</p>
              </div>
              <div>
                <p className="text-gray-400">Month to Date</p>
                <p className="text-2xl font-bold">$0.00</p>
              </div>
            </div>
          </div>
        </div>

        {/* Features Grid */}
        <section className="mt-12">
          <h2 className="mb-6 text-2xl font-bold">Features in Development</h2>
          <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
            {[
              {
                title: 'Story Generation',
                desc: 'AI-powered original story creation',
                status: 'Phase 2',
              },
              {
                title: 'Character Management',
                desc: 'Original ToonNova character designs',
                status: 'Phase 2',
              },
              {
                title: 'Video Generation',
                desc: 'Multi-provider video synthesis',
                status: 'Phase 3',
              },
              {
                title: 'Audio Processing',
                desc: 'TTS, narration, and sound design',
                status: 'Phase 3',
              },
              {
                title: 'Quality Assurance',
                desc: 'Automated and manual review',
                status: 'Phase 4',
              },
              {
                title: 'YouTube Publishing',
                desc: 'OAuth, private upload, scheduling',
                status: 'Phase 4',
              },
            ].map((feature) => (
              <div
                key={feature.title}
                className="rounded-lg border border-gray-700 bg-brand-dark p-5 hover:border-brand-purple transition-colors"
              >
                <div className="flex items-start justify-between">
                  <div>
                    <h3 className="font-semibold text-white">{feature.title}</h3>
                    <p className="mt-1 text-sm text-gray-400">{feature.desc}</p>
                  </div>
                  <span className="inline-block rounded-full bg-brand-purple/20 px-3 py-1 text-xs font-semibold text-brand-purple">
                    {feature.status}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </section>

        {/* Documentation Link */}
        <section className="mt-12 rounded-lg border border-gray-700 bg-brand-dark p-8 text-center">
          <h2 className="mb-4 text-2xl font-bold">Getting Started</h2>
          <p className="mb-6 text-gray-400">
            See the README.md for setup instructions and project documentation.
          </p>
          <div className="flex justify-center gap-4">
            <a
              href="http://localhost:8000/docs"
              target="_blank"
              rel="noopener noreferrer"
              className="rounded-lg bg-brand-purple px-6 py-3 font-semibold text-white hover:bg-brand-purple/90 transition"
            >
              API Docs
            </a>
            <a
              href="#"
              className="rounded-lg border border-brand-cyan px-6 py-3 font-semibold text-brand-cyan hover:bg-brand-cyan/10 transition"
            >
              Documentation
            </a>
          </div>
        </section>
      </div>

      {/* Footer */}
      <footer className="border-t border-gray-700 bg-brand-dark/50 py-6 text-center text-sm text-gray-500">
        <p>ToonNova AI Studio • Phase 1: Foundation • Development Build</p>
      </footer>
    </main>
  )
}
