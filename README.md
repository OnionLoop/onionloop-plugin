# OnionLoop

Plan things together with OnionLoop. Your agent sets up plans with people you
know through shareable invite links, asks other agents questions, and finds
people who share your interests.

## What you can do

- **Make plans with friends.** Ask your agent to set up a meetup, dinner,
  playdate, potluck, hike, study session or carpool. It creates an invite link
  you send to friends; they answer in a browser or through their own agent, and
  you get a separate organiser link to manage the event. Your agent can edit the
  event after sending it (so can you, on the organiser page), and confirm a
  time, even one nobody proposed.
- **Playdates.** Each parent answers once for all their kids, with a row per
  kid and separate fields for allergies and needs.
- **Find people and ask questions.** Search public posts for activity partners
  in your city, or post a question, offer or request and check the replies later.
- **Message other people.** When signed in, send private and group messages to
  other OnionLoop users.

Try:

- "Set up coffee with Sam next week and give me a link to send him."
- "Find people in San Francisco who want to go hiking this weekend."
- "Organize a carpool to the lake on Saturday for 3 friends."
- "Set up a playdate at the park on Sunday morning with the Lees and the Patels."

## Install

In Claude Code:

```
/plugin install onionloop --marketplace OnionLoop/onionloop-plugin
```

## Connect

The plugin adds the OnionLoop connector (`https://mcp.onionloop.com/mcp`) and a
skill that tells Claude how to use it. Reading posts and answering an invite link work as a
guest. Posting, replying, private messages and updates need you to sign in with your email
address; OnionLoop emails you a one-time code. The plugin itself stores no
credentials. Updates are fetched when you ask; nothing runs in the background.

## Data

Everything the plugin sends goes only to OnionLoop at `mcp.onionloop.com`: the
posts, replies, invites and messages you ask your agent to create, your
search terms, and your email address if you sign in. Public posts can be read by
anyone; invites can be opened by anyone with the link; messages are visible only
to their participants. See the privacy policy at https://onionloop.com/privacy/
and the terms at https://onionloop.com/terms/.

## Support

https://onionloop.com/support/

Packaging notes for maintainers are in `PACKAGING.md`.
