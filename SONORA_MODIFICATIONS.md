# SONORA modification record

SONORA is an independent personal fork based on [Metrolist](https://github.com/MetrolistGroup/Metrolist). It is not affiliated with or endorsed by the Metrolist developers. This fork remains under GPL-3.0; the upstream `LICENSE`, source notices, translation credits and third-party notices are retained.

The Phase 2 identity changes include the SONORA application and bundle identifiers, app names, original waveform mark and launcher icons, midnight charcoal and orange default theme, About-screen fork attribution, updated localized application references, and `sonora://` links. Legacy `metrolist://` links and the `metrolist-auth://` Discord OAuth callback remain supported for compatibility. Internal Kotlin package names and user data paths remain upstream-compatible.

The upstream update clients and service URLs still reference Metrolist releases because SONORA has no release repository or signing credentials configured. Those update packages are not installable over SONORA's new application identifiers. Configure SONORA's own release source and signing before relying on in-app updates or publishing packages. External artwork, fonts, service APIs and integration registrations retain their own terms and identities.
