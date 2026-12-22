'use client'

import { useEffect, useState } from 'react'

export default function Home() {
  const [board,setBoard] = useState<{title:string,storyboard:{speaker:string,dialogue:string,action:string,camera:string,video_prompt:string,seconds:number}[]} | null>(null)
  const [episodes, setEpisodes] = useState<{id:string,title:string,status:string}[]>([])
  const [health, setHealth] = useState<Record<string,boolean>>({})
  useEffect(() => {
    const refresh = async () => {
      fetch('/api/story',{cache:'no-store'}).then(r=>r.json()).then(setBoard).catch(()=>setBoard(null))
      try {
        const res = await fetch(process.env.NEXT_PUBLIC_API_URL + '/api/services')
        if (!res.ok) throw Error()
        setHealth(await res.json())
        const list = await fetch(process.env.NEXT_PUBLIC_API_URL + '/api/episodes')
        if (list.ok) setEpisodes(await list.json())
      } catch { setHealth({api:false}) }
    }
    refresh()
    const timer = setInterval(refresh, 15000)
    return () => clearInterval(timer)
  }, [])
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
              <p className="text-sm text-gray-400">Local production</p>
              <p className="text-xs text-gray-500">Publishing blocked</p>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <div className="mx-auto max-w-7xl px-6 py-12">
        <section className="mb-10 grid items-center gap-8 lg:grid-cols-3">
          <video className="w-full rounded-xl lg:col-span-2" controls playsInline preload="metadata" poster="/moonwood/poster.png" src="/moonwood/Finn.mp4" aria-label="Finn follows a firefly in a moonlit forest" />
          <div>
            <p className="mb-3 text-sm uppercase tracking-widest text-brand-cyan">3D motion study / 00:03</p>
            <h2 className="text-4xl font-bold">Finn and the Firefly</h2>
            <p className="my-4 text-gray-300">72 frames rendered in Blender. Full HD at 24 fps. Review the movement, lighting and expressions before production.</p>
            <p className="mb-2 text-gray-400">Three-angle references</p>
            {['Finn','Luna','Milo'].map(name=><a key={name} className="mr-5 text-brand-cyan underline" href={'/moonwood/'+name+'.png'}>{name}</a>)}
          </div>
        </section>
        {board && <section className="mb-10">
          <p className="mb-2 text-sm uppercase tracking-widest text-brand-cyan">Local story draft / Qwen</p>
          <h2 className="text-2xl font-bold">{board.title}</h2>
          {board.storyboard.map((shot,i)=><details className="border-b border-gray-700 py-4" key={i}>
            <summary className="cursor-pointer">{i+1}. {shot.speaker} &middot; {shot.dialogue}</summary>
            <p className="mt-2 text-gray-400">{shot.seconds}s &middot; {shot.video_prompt}</p>
          </details>)}
        </section>}
        <details className="mb-10"><summary className="mb-5 cursor-pointer text-gray-400">Previous 2D pilot and reference sheets</summary>
        <section className="mb-10 grid items-center gap-8 lg:grid-cols-3">
          <video className="w-full rounded-xl lg:col-span-2" controls preload="metadata" poster="/lantern-flight/poster.png" src="/lantern-flight/pilot.mp4" aria-label="Moon Lantern, English with on-screen captions" />
          <div>
            <p className="mb-3 text-sm uppercase tracking-widest text-brand-cyan">Pilot / 00:42</p>
            <h2 className="text-4xl font-bold">Moon Lantern</h2>
            <p className="my-4 text-gray-300">Original 2D animation with Piper English narration, an original score and captions. Awaiting review.</p>
            <p className="mb-2 text-gray-400">Character sheets</p>
            {['Finn','Luna','Milo'].map(name => <a key={name} href={'/lantern-flight/'+name+'.png'} className="mr-5 text-brand-cyan underline">{name}</a>)}
          </div>
        </section>
        </details>
        <section className="mb-10 overflow-auto">
          <h2 className="mb-4 text-xl font-semibold">Production providers</h2>
          <table className="w-full text-left text-sm">
            <thead><tr>{['Provider','Access','Expected output','Time estimate','Estimated USD'].map(h=><th className="p-3 text-gray-400" key={h}>{h}</th>)}</tr></thead>
            <tbody>{[
              ['Blender Cycles + OptiX','Ready / no key','1080p at 24 fps','1.45 s / frame measured','$0 API'],
              ['Local rig + NVENC','Ready / no key','720p at 25 fps','Under 1 min / pilot','$0 API'],
              ['Piper LJSpeech','Ready / no key','English neural voice','Seconds per line','$0 API'],
              ['Ollama Qwen 2.5 1.5B','Local / no key','Draft dialogue','10-120 s / draft','$0 API'],
              ['Runway Gen-4 Image','Locked / RUNWAYML_API_SECRET','720p keyframe','10-120 s','$0.05 / frame'],
              ['Runway Gen-4 Turbo','Locked / same key','5 s animated shot','1-10 min','$0.25 / clip'],
              ['Google Cloud TTS','Locked / GOOGLE_ACCESS_TOKEN','Standard English WAV','1-10 s','$0.004 / 1k chars before allowances'],
              ['YouTube','Locked / desktop OAuth JSON','Private only','Network dependent','$0 API / quota applies'],
              ['Mock suite','Ready / no key','Regression fixtures','Seconds to minutes','$0 API']
            ].map(row=><tr className="border-t border-gray-700" key={row[0]}>{row.map(cell=><td key={cell} className="p-3">{cell}</td>)}</tr>)}</tbody>
          </table>
          <p className="mt-3 text-sm text-gray-400">Planning estimates exclude retries, taxes, electricity and subscriptions. No remote generation or upload authorized.</p>
        </section>
        <div className="grid grid-cols-1 gap-8 md:grid-cols-2 lg:grid-cols-3">
          {/* Status Card */}
          <div className="rounded-lg border border-gray-700 bg-brand-dark p-6">
            <h2 className="mb-4 text-xl font-semibold text-brand-cyan">System Status</h2>
            <div className="space-y-3">
              {['api','database','redis','worker'].map(key =>
                <div key={key} className="flex items-center justify-between">
                  <span className="text-gray-400 uppercase">{key}</span>
                  <span className={health[key] ? 'text-green-400' : 'text-yellow-400'}>
                    {health[key] === undefined ? 'Unknown' : health[key] ? 'Online' : 'Offline'}
                  </span>
                </div>
              )}
            </div>
          </div>

          {/* Quick Stats */}
          <div className="rounded-lg border border-gray-700 bg-brand-dark p-6">
            <h2 className="mb-4 text-xl font-semibold text-brand-purple">Quick Stats</h2>
            <div className="space-y-3">
              <div>
                <p className="text-gray-400">Recent episodes</p>
                <p className="text-3xl font-bold">{episodes.length}</p>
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
                <p className="text-xs text-gray-500">(Paid requests blocked)</p>
              </div>
              <div>
                <p className="text-gray-400">Month to Date</p>
                <p className="text-2xl font-bold">$0.00</p>
              </div>
            </div>
          </div>
        </div>

        <section className="mt-12">
          <h2 className="mb-6 text-2xl font-bold">Review queue</h2>
          {episodes.map(episode => {
            const base = process.env.NEXT_PUBLIC_API_URL + '/api/episodes/' + encodeURIComponent(episode.id) + '/'
            return <article key={episode.id} className="mb-4 rounded-lg border border-gray-700 bg-brand-dark p-6">
              <p className="text-sm text-brand-cyan">{episode.status.replace(/_/g,' ')}</p>
              <h3 className="my-3 text-xl font-bold">{episode.title}</h3>
              {['REVIEW_PENDING','APPROVED','REVISION_REQUIRED'].includes(episode.status) &&
                <div className="flex flex-wrap gap-5 text-brand-cyan underline">
                  {['preview.mp4','short-1.mp4','short-2.mp4','story.json','captions.srt','quality.json'].map(asset =>
                    <a key={asset} href={base+asset}>{asset}</a>)}
                </div>}
            </article>
          })}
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
              href="http://localhost:8000/api/services"
              className="rounded-lg border border-brand-cyan px-6 py-3 font-semibold text-brand-cyan hover:bg-brand-cyan/10 transition"
            >
              Service status
            </a>
          </div>
        </section>
      </div>

      {/* Footer */}
      <footer className="border-t border-gray-700 bg-brand-dark/50 py-6 text-center text-sm text-gray-500">
        <p>ToonNova AI Studio • Local production • Publishing blocked</p>
      </footer>
    </main>
  )
}
