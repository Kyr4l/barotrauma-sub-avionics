// SPDX-License-Identifier: GPL-3.0-only
// Copyright (C) 2026 Kyr4l
// The Link devices in each player's game: their live screens and lamps drawn on the sprites (what the server sends, the game's own
// font, not 7-segment digits), and their windows, opened by selecting the device like a terminal. Drawn by the mod: any OS, no
// companion needed.
#if CLIENT
using Barotrauma;
using Barotrauma.Items.Components;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;

namespace McduCompanion.Links;

internal static class Paint
{
    public static readonly Color Amber = new(240, 168, 48), Green = new(95, 209, 122), White = new(232, 228, 214),
        Red = new(232, 69, 44), Screen = new(63, 224, 122), TaAmber = new(245, 166, 35);

    // A point of the sprite's design (its SVG units: the texture is twice as large) in the world's draw space.
    public static Vector2 Size(Item item) => (item.Sprite?.size ?? item.Prefab.Size) * item.Scale;

    public static Vector2 At(Item item, float vbWidth, float x, float y)
    {
        if (item.FlippedX) x = vbWidth - x;
        Vector2 size = Size(item);  // the sprite as drawn: centred on the item
        Vector2 topLeft = new(item.DrawPosition.X - size.X / 2f, -(item.DrawPosition.Y + size.Y / 2f));
        return topLeft + new Vector2(x, y) * 2f * item.Scale;
    }

    // Text of a given height (design units), left, centre or right of the point.
    // maxWidth (design units, 0: none): a longer text is drawn smaller, so it stays in its window.
    public static void Text(SpriteBatch sb, Item item, float vbWidth, string text, float x, float y, float height, Color color, int align, GUIFont font = null, float maxWidth = 0)
    {
        if (string.IsNullOrEmpty(text)) return;
        font ??= GUIStyle.MonospacedFont ?? GUIStyle.UnscaledSmallFont;
        if (font?.Value == null) return;
        float scale = height * 2f * item.Scale / Math.Max(font.LineHeight, 1f);
        Vector2 size = font.MeasureString(text) * scale;
        float max = maxWidth * 2f * item.Scale;
        if (max > 0 && size.X > max)
        {
            y += height * (1f - max / size.X) / 2f;  // smaller, round the same middle
            scale *= max / size.X;
            size *= max / size.X;
        }
        Vector2 p = At(item, vbWidth, x, y);
        if (align == 0) p.X -= size.X / 2f;
        else if (align > 0) p.X -= size.X;
        font.DrawString(sb, text, p, color, 0f, Vector2.Zero, scale, SpriteEffects.None, Math.Max(item.SpriteDepth - 0.0002f, 0f));
    }

    // A filled box over the sprite (under the text drawn on it; `over` a little above the sprite, a larger one nearer the text).
    public static void Box(SpriteBatch sb, Item item, float vbWidth, float x, float y, float w, float h, Color color, float over = 0.0001f)
    {
        Vector2 p = At(item, vbWidth, item.FlippedX ? x + w : x, y);
        GUI.DrawRectangle(sb, p, new Vector2(w, h) * 2f * item.Scale, color, isFilled: true, depth: Math.Max(item.SpriteDepth - over, 0f));
    }

    private static readonly Color Lens = new(18, 19, 17);

    // A pushbutton of the sprite lit: its lens (covered first, so the sprite's own word doesn't show twice) in the colour, its
    // word brighter.
    public static void LitKey(SpriteBatch sb, Item item, float vbWidth, float x, float y, float w, float h, Color color, string word, float height)
    {
        Box(sb, item, vbWidth, x, y, w, h, Lens, 0.00005f);
        Box(sb, item, vbWidth, x, y, w, h, color * 0.5f);
        Text(sb, item, vbWidth, word, x + w / 2f, y + (h - height) / 2f, height, Color.Lerp(color, Color.White, 0.55f), 0, GUIStyle.SmallFont, w - 2f);
    }

    public static void Lamp(SpriteBatch sb, Item item, float vbWidth, float x, float y, float r, Color color, bool glow = true)
    {
        Vector2 c = At(item, vbWidth, x, y);
        float rr = r * 2f * item.Scale;
        if (glow) sb.DrawCircle(c, rr * 1.9f, 16, color * 0.18f, rr * 1.8f);
        sb.DrawCircle(c, rr * 0.5f, 16, color, rr);
    }

    // Low power: the screens flicker.
    public static float Flicker(LinkDevice d) => d.State == PowerState.Low && Random.Shared.NextDouble() < 0.25 ? 0.35f : 1f;

    // A window's on / off pair, segmented as the game's.
    public static (GUIButton off, GUIButton on) Pair(GUILayoutGroup parent, string label, Action<bool> set)
    {
        var row = new GUILayoutGroup(new RectTransform(new Vector2(1f, 0.16f), parent.RectTransform), isHorizontal: true) { Stretch = true, RelativeSpacing = 0.02f };
        new GUITextBlock(new RectTransform(new Vector2(0.4f, 1f), row.RectTransform), Loc.Ui(label), font: GUIStyle.SubHeadingFont);
        var off = new GUIButton(new RectTransform(new Vector2(0.3f, 1f), row.RectTransform), Loc.Ui("OFF")) { OnClicked = (_, _) => { set(false); return true; } };
        var on = new GUIButton(new RectTransform(new Vector2(0.3f, 1f), row.RectTransform), Loc.Ui("ON")) { OnClicked = (_, _) => { set(true); return true; } };
        return (off, on);
    }

    public static GUITextBlock Row(GUILayoutGroup parent, string label, out GUITextBlock value)
    {
        var row = new GUILayoutGroup(new RectTransform(new Vector2(1f, 0.12f), parent.RectTransform), isHorizontal: true) { Stretch = true };
        var l = new GUITextBlock(new RectTransform(new Vector2(0.5f, 1f), row.RectTransform), Loc.Ui(label));
        value = new GUITextBlock(new RectTransform(new Vector2(0.5f, 1f), row.RectTransform), "", textAlignment: Alignment.CenterRight);
        return l;
    }

    public static GUILayoutGroup Body(GUIFrame frame, string title)
    {
        var body = new GUILayoutGroup(new RectTransform(new Vector2(0.88f, 0.84f), frame.RectTransform, Anchor.Center)) { RelativeSpacing = 0.03f, Stretch = true };
        new GUITextBlock(new RectTransform(new Vector2(1f, 0.14f), body.RectTransform), Loc.Ui(title), font: GUIStyle.SubHeadingFont);
        return body;
    }

    // A device wired to this one, as its window says it: what is wrong with it, or AVAIL.
    public static string Status(LinkDevice d) => Loc.Ui(d == null ? "NOT WIRED" : !d.Installed ? "NOT FIXED" : d.State switch
    {
        PowerState.Off => "OFF", PowerState.NoPower => "NO POWER", PowerState.Test => "TEST", PowerState.Low => "LOW POWER", _ => "AVAIL",
    });
}

public sealed partial class McduLink : IDrawableComponent
{
    private const float VbW = 150;
    public Vector2 DrawSize => Paint.Size(item);

    // The sprite (tools/sprites/family): the screen at 30,30 (90 x 66), under it the lamps FAIL, FM and MSG.
    public void Draw(SpriteBatch sb, bool editing, float itemDepth = -1, Color? overrideColor = null)
    {
        if (item.ParentInventory != null) return;
        float a = Paint.Flicker(this);
        bool test = State == PowerState.Test;
        if (Working || test)
            for (int i = 0; i < Lines; i++) Paint.Text(sb, item, VbW, Screen[i], 34, 31.6f + 10.6f * i, 9, Paint.Screen * a, -1, maxWidth: 84);
        // FM: white linked, green with the autopilot on; FAIL: low power
        if (Lamp != LampState.Dark || test) Paint.Lamp(sb, item, VbW, 79, 110.5f, 2.6f, (Lamp == LampState.Engaged && !test ? Paint.Green : Paint.White) * a);
        if (State == PowerState.Low || test) Paint.Lamp(sb, item, VbW, 60, 110.5f, 2.6f, Paint.Amber * a);
        if (test) Paint.Lamp(sb, item, VbW, 98, 110.5f, 2.6f, Paint.White * a);
    }

    private GUIButton powerOff, powerOn;
    private GUITextBlock fcuText, tcasText, helmText, supplyText;

    protected override void ClientUpdate(float deltaTime) { }

    public override void UpdateHUDComponentSpecific(Character character, float deltaTime, Camera cam)
    {
        if (GuiFrame == null) return;
        if (powerOn == null)
        {
            var body = Paint.Body(GuiFrame, "MCDU");
            (powerOff, powerOn) = Paint.Pair(body, "Power", on => Net.Device(item, DeviceField.Power, on ? 1 : 0));
            Paint.Row(body, "FCU", out fcuText);
            Paint.Row(body, "TCAS", out tcasText);
            Paint.Row(body, "HELM WIRE", out helmText);
            Paint.Row(body, "SUPPLY", out supplyText);
        }
        powerOn.Selected = SwitchedOn;
        powerOff.Selected = !SwitchedOn;
        fcuText.Text = Paint.Status(Wired<FcuLink>(item, "fcu_in").FirstOrDefault());
        TcasUnit tcas = Wired<TcasUnit>(item, "tcas_in").FirstOrDefault();
        tcasText.Text = tcas is { Working: true, Installed: true } ? TcasUnit.ModeName(tcas.Mode) : Paint.Status(tcas);
        helmText.Text = Loc.Ui(WiredTo(item, "helm_out", c => c.Name == "velocity_in") ? "OK" : "CHECK");
        supplyText.Text = Loc.Ui(State switch { PowerState.Off => "OFF", PowerState.NoPower => "NO POWER", PowerState.Low => "LOW", PowerState.Test => "TEST", _ => "NORMAL" });
    }
}

public sealed partial class FcuLink : IDrawableComponent
{
    private const float VbW = 200;
    private static readonly float[] Cells = { 30, 64, 98, 132 };  // the window's four values (12..150, 34..52)
    // the pushbuttons AP1, EXPED and APPR (159, y, 30 x 15)
    private static readonly (byte bit, string word, float y, Color colour)[] Keys =
        { (FcuLamp.Ap1, "AP1", 20, Paint.Green), (FcuLamp.Exped, "EXPED", 42, Paint.Green), (FcuLamp.Appr, "APPR", 64, new Color(127, 216, 255)) };
    public Vector2 DrawSize => Paint.Size(item);

    public void Draw(SpriteBatch sb, bool editing, float itemDepth = -1, Color? overrideColor = null)
    {
        if (item.ParentInventory != null || !(Working || State == PowerState.Test)) return;
        McduLink m = Mcdu;
        FcuView v = m == null || !m.Working ? FcuView.Dashes : m.Strip;
        if (State == PowerState.Test) v = new FcuView { Spd = "888", Hdg = "888", Alt = "88888", Vs = "+8888" };
        float a = Paint.Flicker(this);
        bool test = State == PowerState.Test, blink = Timing.TotalTime % 1.0 < 0.5;
        string[] vals = { v.Spd, v.Hdg, v.Alt, (v.Sign ?? "") + v.Vs };
        for (int i = 0; i < 4; i++) Paint.Text(sb, item, VbW, vals[i], Cells[i], 37, 12, Paint.Amber * a, 0, maxWidth: 32);
        foreach (var (bit, word, y, colour) in Keys)
            if (test || (v.Lamps & bit) != 0 || ((v.Flash & bit) != 0 && blink)) Paint.LitKey(sb, item, VbW, 159, y, 30, 15, colour * a, word, 8);
        Paint.Lamp(sb, item, VbW, 177, 89, 3.2f, (test ? Paint.White : Paint.Green) * a);  // PWR
    }

    private GUIButton powerOff, powerOn;
    private GUITextBlock mcduText, displayText;

    public override void UpdateHUDComponentSpecific(Character character, float deltaTime, Camera cam)
    {
        if (GuiFrame == null) return;
        if (powerOn == null)
        {
            var body = Paint.Body(GuiFrame, "FCU");
            (powerOff, powerOn) = Paint.Pair(body, "Power", on => Net.Device(item, DeviceField.Power, on ? 1 : 0));
            Paint.Row(body, "MCDU", out mcduText);
            Paint.Row(body, "DISPLAY", out displayText);
        }
        powerOn.Selected = SwitchedOn;
        powerOff.Selected = !SwitchedOn;
        mcduText.Text = Paint.Status(Mcdu);
        displayText.Text = Loc.Ui(State switch { PowerState.Off => "OFF", PowerState.NoPower => "NO POWER", PowerState.Low => "LOW", PowerState.Test => "TEST", _ => "ON" });
    }
}

public sealed partial class TcasUnit : IDrawableComponent
{
    private const float VbW = 150;
    public Vector2 DrawSize => Paint.Size(item);

    public void Draw(SpriteBatch sb, bool editing, float itemDepth = -1, Color? overrideColor = null)
    {
        if (item.ParentInventory != null || !(Working || State == PowerState.Test)) return;
        float a = Paint.Flicker(this);
        Paint.Text(sb, item, VbW, State == PowerState.Test ? "8888" : ModeName(Mode), 112, 27, 9, Paint.Amber * a, 0, maxWidth: 48);
        if (Ta || State == PowerState.Test) Paint.LitKey(sb, item, VbW, 86, 45, 22, 15, Paint.TaAmber * a, "TA", 8);
        if (Ra || State == PowerState.Test) Paint.LitKey(sb, item, VbW, 114, 45, 22, 15, Paint.Red * a, "RA", 8);
    }

    private GUIButton[] modes;
    private GUITextBlock mcduText, contactsText, nearestText;

    public override void UpdateHUDComponentSpecific(Character character, float deltaTime, Camera cam)
    {
        if (GuiFrame == null) return;
        if (modes == null)
        {
            var body = Paint.Body(GuiFrame, "TCAS UNIT");
            var row = new GUILayoutGroup(new RectTransform(new Vector2(1f, 0.16f), body.RectTransform), isHorizontal: true) { Stretch = true, RelativeSpacing = 0.02f };
            new GUITextBlock(new RectTransform(new Vector2(0.28f, 1f), row.RectTransform), Loc.Ui("Mode"), font: GUIStyle.SubHeadingFont);
            modes = new GUIButton[3];
            for (int i = 0; i < 3; i++)
            {
                int mode = i;
                modes[i] = new GUIButton(new RectTransform(new Vector2(0.24f, 1f), row.RectTransform), ModeName((TcasMode)i))
                {
                    OnClicked = (_, _) => { Net.Device(item, DeviceField.TcasMode, mode); return true; },
                };
            }
            Paint.Row(body, "MCDU", out mcduText);
            Paint.Row(body, "CONTACTS", out contactsText);
            Paint.Row(body, "NEAREST", out nearestText);
        }
        for (int i = 0; i < 3; i++) modes[i].Selected = (int)Mode == i;
        mcduText.Text = Paint.Status(Mcdu);
        contactsText.Text = Working ? Contacts.ToString() : "--";
        nearestText.Text = Working && NearestM >= 0 ? NearestM + " m" : "--";
    }
}

public sealed partial class LinkRemote : IDrawableComponent
{
    private const float VbW = 70, Top = 11;  // the sprite starts 11 units above the casing: the stub antenna
    public Vector2 DrawSize => Paint.Size(item);

    public void Draw(SpriteBatch sb, bool editing, float itemDepth = -1, Color? overrideColor = null)
    {
        if (item.ParentInventory != null) return;
        // the window (15, 14, 40 x 26): the status, and the distance to the MCDU while linked
        Paint.Text(sb, item, VbW, ScreenText, 35, Top + 16.5f, 9, Paint.Amber, 0, maxWidth: 36);
        if (Status == RemoteStatus.Linked) Paint.Text(sb, item, VbW, $"{DistanceM:0} M", 35, Top + 29, 7, Paint.White * 0.8f, 0, maxWidth: 36);
        Color lamp = Status switch { RemoteStatus.Linked => Paint.Green, RemoteStatus.LinkLost or RemoteStatus.NoBattery => Paint.Amber, _ => Color.Transparent };
        if (lamp != Color.Transparent) Paint.Lamp(sb, item, VbW, 56, Top + 66, 2.3f, lamp);
    }

    private GUITextBlock statusText, batteryText, signalText, drawText;

    public override void UpdateHUDComponentSpecific(Character character, float deltaTime, Camera cam)
    {
        if (GuiFrame == null) return;
        if (statusText == null)
        {
            var body = Paint.Body(GuiFrame, "PILOT REMOTE");
            Paint.Row(body, "STATUS", out statusText);
            Paint.Row(body, "BATTERY", out batteryText);
            Paint.Row(body, "SIGNAL", out signalText);
            Paint.Row(body, "DRAW", out drawText);
        }
        statusText.Text = Loc.Ui(Status switch
        {
            RemoteStatus.Linked => "LINKED", RemoteStatus.LinkLost => "LINK LOST", RemoteStatus.NoBattery => "NO BATT",
            RemoteStatus.NotAllowed => "NOT ALLOWED", RemoteStatus.NoLink => "NO MCDU", _ => "OFF",
        });
        Item battery = item.OwnInventory?.AllItems.FirstOrDefault(i => i.HasTag("mobilebattery".ToIdentifier()));
        batteryText.Text = battery == null ? Loc.Ui("NONE") : $"{(int)battery.ConditionPercentage} %";
        signalText.Text = On ? $"{DistanceM:0} m  +{TxDbm:0} dBm" : "--";
        drawText.Text = On ? (DrawUnits <= 0 ? "0" : DrawUnits.ToString("0.00")) : "--";
    }
}
#endif
