# Reference — Choosing a Video Avatar Provider (Level 3b)

All providers below plug into the same LiveKit agent worker (`ref-10-levels.md`, level 3b): only the `AvatarSession` line, the package, and the keys change. That makes the provider swappable later — keep the choice in config, not scattered through the code.

This list is from the LiveKit Agents avatar docs (checked December 2026). Providers, plugin arguments, and prices change: confirm in S7 at `https://docs.livekit.io/agents/models/avatar/` and on each provider's pricing page. Don't quote a price to the user without the source and the date.

| Provider | Python plugin | Node plugin | Keys | Face comes from | Notes |
|---|---|---|---|---|---|
| Anam | `livekit-plugins-anam` | `@livekit/agents-plugin-anam` | `ANAM_API_KEY`, avatar id | Stock gallery or custom avatar id | Proven in production use. Also has a browser SDK that needs no LiveKit. Publishes per-minute pricing with a small free tier. |
| Beyond Presence | `livekit-plugins-bey` | `@livekit/agents-plugin-bey` | `BEY_API_KEY` | Avatar id (has a default) | |
| bitHuman | `livekit-plugins-bithuman` | — | `BITHUMAN_API_SECRET` | `.imx` model file, an image, or avatar id | Can render locally from a model file (uses the worker's CPU) — an option when per-minute cloud cost or data residency matters. |
| D-ID | `livekit-plugins-did` | `@livekit/agents-plugin-did` | `DID_API_KEY` | D-ID agent id (expressive presenter) | |
| LemonSlice | `livekit-plugins-lemonslice` | `@livekit/agents-plugin-lemonslice` | `LEMONSLICE_API_KEY` | Any image URL or image | Face from a single image. |
| LiveAvatar (HeyGen) | `livekit-plugins-liveavatar` | — | `LIVEAVATAR_API_KEY`, avatar id | Avatar id | |
| Simli | `livekit-plugins-simli` | — | `SIMLI_API_KEY`, face id | Face id | |
| Tavus | `livekit-plugins-tavus` | `@livekit/agents-plugin-tavus` | `TAVUS_API_KEY` | Face/replica id (has a stock default) | |
| Others listed by LiveKit | Avatario, AvatarTalk, Keyframe, Protoface, Runway, Spatius, Synthesia, TruGen | some | per provider | per provider | Check the LiveKit page for each. Spatius renders in the browser and needs its own client SDK. |

## How to shortlist

Ask the user, then propose two or three:

1. **Budget.** Per-minute cost × expected minutes per month × concurrent sessions. If cost is the main worry, compare current published prices, consider bitHuman's local rendering, and remind them that level 3a (free) may be enough.
2. **Face.** A stock avatar is fastest. A custom face means either a provider that builds one from an image (LemonSlice, bitHuman, others) or a provider-side studio step the user does themselves — this agent doesn't create avatars.
3. **Stack.** Python worker supports every provider; a Node worker only those with a Node plugin.
4. **Concurrency and session length.** Plans often cap simultaneous sessions and conversation length. Match them to the S6 caps.
5. **Data.** The avatar provider receives the agent's audio (and so its words). If conversations include personal data, the provider becomes a processor — flag it for `gdpr-controls-reviewer`.

## Provider swap checklist

When the user switches provider: change the plugin dependency, the `AvatarSession(...)` line and its settings, the keys in `.env.example`, and the setup guide. Nothing in the browser or the token endpoint should change — if it does, the integration leaked provider detail into the wrong layer.
