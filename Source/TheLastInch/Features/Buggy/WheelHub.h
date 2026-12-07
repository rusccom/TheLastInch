#pragma once

#include "CoreMinimal.h"

struct FWheelSetup;

/** Forces on a hub along its strut for one step, N, positive down the strut. */
struct FHubPush
{
	/** Spring, damper, bump stop and anti-roll bar; the chassis takes the same force up the strut. */
	double Strut = 0.0;
	/** The tyre standing on the ground; it never pulls. */
	double Tyre = 0.0;
};

/** The strut between the chassis and the hub's own body: a spring that goes slack below its free length, a damper,
 *  the bump stop and the anti-roll bar's push, all taken where the hub will be at the end of the step (backward Euler)
 *  so the stiff tyre and bump stop stay stable at the physics rate. The droop stop and the strut's metal end are the
 *  limits of the hub's sliding joint. */
struct FWheelHub
{
	/** Measured this step: drop below the top of travel, m (negative inside the bump stop), and its rate, m/s,
	 *  positive extending. */
	double Drop = 0.0;
	double Rate = 0.0;
	/** Gravity along the strut, m/s^2, positive down it. */
	double Sag = 0.0;
	/** Anti-roll bar force this step, N; positive pushes the hub down and the chassis up. */
	double Bar = 0.0;
	/** Normal approach speed of the ground at Rate = 0, m/s: (v_ground - v_hub) | Normal - Lean * Rate. */
	double GroundBias = 0.0;

	/** Touch: drop where the tyre meets the ground. Lean: cosine of contact normal to strut, 0 off the ground.
	 *  Preload: spring force at ride height. */
	FHubPush Step(const FWheelSetup& Setup, double Touch, double Lean, double Preload, double DeltaTime) const;

private:
	bool TyreActive(const FWheelSetup& Setup, double Touch, double Lean) const;
	bool RimActive(const FWheelSetup& Setup, double Touch, double Lean) const;
	double TyrePush(const FWheelSetup& Setup, double Touch, double Lean) const;
	double Tyre(const FWheelSetup& Setup, double Touch, double Lean, double End, double Next) const;
	double Strut(const FWheelSetup& Setup, double Preload, double End, double Next) const;
	/** Coil force with the hub at the top of travel. */
	static double Seat(const FWheelSetup& Setup, double Preload);
};
