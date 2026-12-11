# ARIZ Long-Term Widget & Notifications

## Widget iPhone (Scriptable)
1. Install **Scriptable** from the App Store.
2. Open this repository file: [ARIZ Long-Term Widget.js](https://github.com/kamaruzulfa/ARIZ-CRYPTO-SCANNER/blob/main/ARIZ%20LongTerm%20Widget.js).
3. Copy all code into a new Scriptable script named **ARIZ Long-Term Radar**.
4. On iPhone Home Screen, long-press an empty area → **Edit** → **Add Widget** → Scriptable → choose Medium or Large.
5. Long-press the Scriptable widget → Edit Widget → select **ARIZ Long-Term Radar**.

## Notifications
1. Install **ntfy** from the App Store.
2. Subscribe to this topic: `ariz-lt-3e2z1k6gmqpioota7kojvv5i7423mpwv`
3. Allow notifications when iOS asks.
4. GitHub Actions checks the Long-Term Radar every 15 minutes and sends a notification when a coin newly enters near-support, support-respected, or support-broken state.

## Notes
- This is separate from the browser tab; GitHub Actions performs scheduled checks.
- The Home Screen widget refresh timing is controlled by iOS; it is not guaranteed to refresh exactly every 30 minutes.
- The ntfy topic is an unguessable public topic name. Do not post it publicly. Anyone who knows the topic may be able to subscribe or publish unless access controls are configured.
- The feed and alerts cover only the Long-Term Support Radar assets, not Market Radar or the other scanner panels.
