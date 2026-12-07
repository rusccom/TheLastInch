#pragma once

#include "CoreMinimal.h"

/** What the driver and drivetrain ask of one wheel for a physics step. */
struct FWheelCommand
{
	double SteerDeg = 0.0;
	/** Hub motor torque, N m, positive forward. */
	double DriveTorque = 0.0;
	/** Friction brake torque, N m, always opposing the wheel's spin. */
	double BrakeTorque = 0.0;
};
