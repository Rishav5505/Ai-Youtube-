import { readFile } from 'node:fs/promises'
import { resolve } from 'node:path'
import { NextResponse } from 'next/server'

export const dynamic = 'force-dynamic'
export async function GET() {
  const path = resolve(process.cwd(), '../../output/latest-board.json')
  try {
    const board = JSON.parse(await readFile(path, 'utf8'))
    return NextResponse.json(board, {headers: {'Cache-Control': 'no-store'}})
  } catch {
    return NextResponse.json(null)
  }
}
