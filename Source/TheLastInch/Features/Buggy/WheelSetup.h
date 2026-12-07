#pragma once

#include "CoreMinimal.h"
#include "WheelSetup.generated.h"

/** Suspension, wheel and tyre of one corner, SI units. */
USTRUCT(BlueprintType)
struct FWheelSetup
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, Category = "Wheel", meta = (Units = "Meters"))
	float Radius = 0.506f;

	/** Tread width; the tyre's shoulders are round, a torus as wide as this. */
	UPROPERTY(EditAnywhere, Category = "Wheel", meta = (Units = "Meters"))
	float Width = 0.426f;

	/** Suspension travel below the station. */
	UPROPERTY(EditAnywhere, Category = "Wheel", meta = (Units = "Meters"))
	float Travel = 0.36f;

	/** N/m; with about 108 kg of chassis on each corner the body bobs at 1.5 Hz, a soft off-road ride. */
	UPROPERTY(EditAnywhere, Category = "Wheel")
	float Spring = 9500.f;

	/** N s/m; about half of critical for the body, a fifth for the hub bouncing on its tyre. */
	UPROPERTY(EditAnywhere, Category = "Wheel")
	float Damper = 1000.f;

	/** Ride height as a share of travel below the station, where the spring carries the sprung weight. */
	UPROPERTY(EditAnywhere, Category = "Wheel")
	float Target = 0.38f;

	/** N/m once the hub passes the station (bump stop). */
	UPROPERTY(EditAnywhere, Category = "Wheel")
	float BumpStop = 250000.f;

	/** N s/m inside the bump stop; near-critical so a bottomed wheel soaks the hit instead of springing the chassis off. */
	UPROPERTY(EditAnywhere, Category = "Wheel")
	float BumpDamper = 12000.f;

	/** How far the bump stop squeezes before the strut ends metal on metal. */
	UPROPERTY(EditAnywhere, Category = "Wheel", meta = (Units = "Meters"))
	float BumpRoom = 0.1f;

	/** Unsprung body riding the strut under its own weight: hub motor, upright, brake, wheel and tyre, kg. */
	UPROPERTY(EditAnywhere, Category = "Wheel", meta = (Units = "Kilograms"))
	float HubMass = 45.f;

	/** Radial stiffness of the tyre's carcass and air, N/m: an off-road tyre at low pressure, about 0.8-1 bar. */
	UPROPERTY(EditAnywhere, Category = "Tyre")
	float TyreRate = 75000.f;

	/** Radial hysteresis damping of the tyre's carcass and air, N s/m. */
	UPROPERTY(EditAnywhere, Category = "Tyre")
	float TyreDamper = 250.f;

	/** Radial squish along the contact normal before the tyre pinches down onto the rim. */
	UPROPERTY(EditAnywhere, Category = "Tyre", meta = (Units = "Meters"))
	float Sidewall = 0.16f;

	/** Extra radial stiffness once the tyre bottoms onto the rim, N/m. */
	UPROPERTY(EditAnywhere, Category = "Tyre")
	float RimStop = 400000.f;

	/** Extra radial damping inside the rim stop so a pinch-flat hit is soaked instead of bouncing back, N s/m. */
	UPROPERTY(EditAnywhere, Category = "Tyre")
	float RimDamper = 6000.f;

	/** Wheel, tyre and hub-motor rotor, kg m^2. */
	UPROPERTY(EditAnywhere, Category = "Wheel")
	float Inertia = 4.f;

	/** Friction with dry crusted soil at the grip peak, and once the tread slides. */
	UPROPERTY(EditAnywhere, Category = "Tyre")
	float PeakFriction = 0.9f;

	UPROPERTY(EditAnywhere, Category = "Tyre")
	float SlideFriction = 0.7f;

	/** Off-road lug bite in 4x4 low-range crawl where slow knobbly tread digs into soil and rock. */
	UPROPERTY(EditAnywhere, Category = "Tyre")
	float CrawlFriction = 1.18f;

	/** Slip (slip ratio, tangent of the slip angle) at the grip peak, and how much further slip fades it to sliding. */
	UPROPERTY(EditAnywhere, Category = "Tyre")
	float PeakSlip = 0.1f;

	UPROPERTY(EditAnywhere, Category = "Tyre")
	float SlipFade = 0.15f;

	/** Below this rolling speed slip is measured against it, so a tyre at rest still holds. */
	UPROPERTY(EditAnywhere, Category = "Tyre", meta = (Units = "MetersPerSecond"))
	float SlipFloor = 1.f;

	/** Cornering and driving stiffness: newtons per newton of load per unit slip. */
	UPROPERTY(EditAnywhere, Category = "Tyre")
	float Stiffness = 10.f;

	/** Distance the tyre rolls to build up its force. */
	UPROPERTY(EditAnywhere, Category = "Tyre", meta = (Units = "Meters"))
	float RelaxationLength = 0.5f;

	/** Damping of the tread's deflection, N s/m. */
	UPROPERTY(EditAnywhere, Category = "Tyre")
	float TreadDamping = 1000.f;

	/** Rolling resistance on soil: share of the load. */
	UPROPERTY(EditAnywhere, Category = "Tyre")
	float RollingResistance = 0.03f;
};
