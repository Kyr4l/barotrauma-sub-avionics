// SPDX-License-Identifier: GPL-3.0-only
// Copyright (C) 2026 Kyr4l
// Fuel predictions: the reactors' fuel on board, how fast it burns, the economic speed for the cost index, and the fuel left at a
// waypoint (EFOB). From the game's own formulas: drag goes with the square of the speed and an engine draws power with its force
// to the power 1.5, so the engines draw with the cube of the speed (Engine.ForceToPowerExponent, SubmarineBody drag); a reactor's
// rods wear with its fission rate (ReactorBase.GetCurrentFuelConsumption), and at a steady temperature the fission rate follows
// temperature + turbine, the turbine following the load: the burn goes with (0.55 x max output + load), as MANAGED aims at 55.
// The burn itself is measured, whatever runs the reactor (MANAGED, AUTO, a player at it); the model only scales it to another speed.
using Barotrauma;
using Barotrauma.Items.Components;

namespace McduCompanion.Links;

public sealed class FuelPred
{
    private const float Smooth = 60f;     // s: the measured burn's time constant
    private const float KnownAfter = 20f; // s of measurement before EFOB shows
    public const float EconMin = 0.35f, CruiseMax = 0.92f;  // fractions of the top speed

    private readonly Brain b;
    public FuelPred(Brain brain) => b = brain;

    private float lastFuel = -1f, measured;
    private float burn;  // fuel units a second, smoothed (one full rod = 100)

    public float FuelNow { get; private set; }  // the rods' condition summed over the reactors: 100 = one full rod
    public bool Known => measured >= KnownAfter && FuelNow > 0f;
    public float BurnNow => burn;

    // What the reactors power (the grid's load), what the engines draw of it now and at full force, and the reactors' maximum.
    private float loadKw, engineNowKw, engineMaxKw, maxOutKw;
    // The economic speed (a fraction of the top speed: the least fuel a kilometre), smoothed so the cruise speed doesn't wander.
    public float EconFraction { get; private set; } = CruiseMax;

    public void Update(float dt, IReadOnlyList<Engine> engines)
    {
        float fuel = 0f, load = 0f, maxOut = 0f;
        foreach (ReactorUnit u in b.ReactorUnits)
        {
            ReactorBase r = u.Device;
            if (r == null || r.Item.Removed) continue;
            fuel += r.Item.ContainedItems.Sum(i => i.Condition);
            load = Math.Max(load, r.Load);  // reactors on one grid each see the whole load
            maxOut += r.MaxPowerOutput;
        }
        FuelNow = fuel;
        loadKw = load;
        maxOutKw = maxOut;
        engineNowKw = 0f;
        engineMaxKw = 0f;
        foreach (Engine e in engines)
        {
            if (e?.Item == null || e.Item.Removed) continue;
            engineMaxKw += e.PowerConsumption;
            engineNowKw += e.PowerConsumption * MathF.Pow(Math.Abs(e.Force) / 100f, 1.5f);
        }

        // the burn: what the rods lost; a rod put in or taken out starts the count again
        if (lastFuel >= 0f && dt > 0f)
        {
            float lost = lastFuel - fuel;
            if (lost >= 0f && lost < 20f)
            {
                burn += (lost / dt - burn) * Math.Min(1f, dt / Smooth);
                measured += dt;
            }
        }
        lastFuel = fuel;

        float econ = Econ();
        EconFraction += (econ - EconFraction) * Math.Min(1f, dt / 30f);
    }

    // The speed (fraction of the top speed) that burns the least fuel a kilometre: fuel a second goes with (A + P0 + Pe s^3), a
    // kilometre takes 1/s, least at s = cbrt((A + P0) / (2 Pe)). No engine figures, or no reactor: as fast as cruise allows.
    private float Econ()
    {
        if (engineMaxKw < 1f || maxOutKw < 1f) return CruiseMax;
        float fixedKw = 0.55f * maxOutKw + Math.Max(0f, loadKw - engineNowKw);
        return Math.Clamp(MathF.Cbrt(fixedKw / (2f * engineMaxKw)), EconMin, CruiseMax);
    }

    // The burn (fuel units a second) at a speed given as a fraction of the top speed, from the one measured now.
    public float BurnAt(float fraction)
    {
        float a = 0.55f * maxOutKw;
        float now = a + loadKw;
        if (now < 1f) return burn;
        float then = a + Math.Max(0f, loadKw - engineNowKw) + engineMaxKw * fraction * fraction * fraction;
        return burn * then / now;
    }
}
