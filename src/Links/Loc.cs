// SPDX-License-Identifier: GPL-3.0-only
// Copyright (C) 2026 Kyr4l
// The mod's texts in the player's language (Content/Texts/*.xml), for what the game draws in its own fonts: device windows, mod
// settings. Each text's tag comes from its English: "NOT WIRED" -> subavionics.ui.notwired. What the avionics screens show (MCDU,
// FCU, ECAM, the nav terminal's modes) stays in English, as on an airliner; the real MCDU has plain capitals only.
using System.Text;
using Barotrauma;

namespace McduCompanion.Links;

public static class Loc
{
    private static readonly Dictionary<string, string> cache = new();
    private static LanguageIdentifier cachedFor = LanguageIdentifier.None;

    public static string Tag(string english)
    {
        var sb = new StringBuilder("subavionics.ui.");
        foreach (char c in english) if (char.IsAsciiLetterOrDigit(c)) sb.Append(char.ToLowerInvariant(c));
        return sb.ToString();
    }

    // The text in the player's language; the English when there is none. Cached (device windows ask every frame).
    public static string Ui(string english)
    {
        if (string.IsNullOrEmpty(english)) return english;
        LanguageIdentifier lang = GameSettings.CurrentConfig.Language;
        if (lang != cachedFor) { cache.Clear(); cachedFor = lang; }
        if (cache.TryGetValue(english, out string s)) return s;
        LocalizedString t = TextManager.Get(Tag(english));
        s = t.Loaded && !string.IsNullOrEmpty(t.Value) ? t.Value : english;
        cache[english] = s;
        return s;
    }

    // For the game's settings, which take a LocalizedString: follows a change of language by itself.
    public static LocalizedString Label(string english) => TextManager.Get(Tag(english)).Fallback(english);
}
