import type { Register } from 'claude-code'

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.command.register({ name: 'index', description: 'Show all skills with codes like P1' })
    return next(e)
  })

  on('command.run', { command: 'index' }, async $ => {
    const text = await $.fs.read(`${await $.env.get('HOME')}/.agents/skills-index.txt`)
    return { text, context: [text] }
  })
}
