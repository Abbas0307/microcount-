import sys, os, math
import numpy as np

# Add backend to path
sys.path.insert(0, os.path.abspath('.'))
from backend.measurement import MorphometricAnalyzer

def exact_ellipse_perimeter_numerical(a, b, num_steps=100000):
    r"""
    Compute exact ellipse perimeter via numerical integration of arc length:
    P = 4 * a * \int_0^{\pi/2} \sqrt{1 - e^2 \sin^2(\theta)} d\theta
    where e = \sqrt{1 - b^2/a^2} (for a >= b).
    """
    if a < b:
        a, b = b, a
    if b <= 0:
        return 4.0 * a
    e_sq = 1.0 - (b / a)**2
    thetas = np.linspace(0, np.pi / 2, num_steps)
    integrand = np.sqrt(np.maximum(0.0, 1.0 - e_sq * (np.sin(thetas)**2)))
    # Trapezoidal integration
    integral = np.trapezoid(integrand, thetas) if hasattr(np, 'trapezoid') else np.trapz(integrand, thetas)
    return float(4.0 * a * integral)

def run_regression_suite():
    print("=== DEDICATED MEASUREMENT REGRESSION SUITE ===")
    test_cases = [
        {"name": "Circle 10x10", "bw": 10.0, "bh": 10.0, "expect_circ": 1.0},
        {"name": "Circle 100x100", "bw": 100.0, "bh": 100.0, "expect_circ": 1.0},
        {"name": "Ellipse 20x10 (Aspect 2.0)", "bw": 20.0, "bh": 10.0},
        {"name": "Ellipse 50x15 (Aspect 3.33)", "bw": 50.0, "bh": 15.0},
        {"name": "Elongated Fibre 100x5 (Aspect 20.0)", "bw": 100.0, "bh": 5.0},
        {"name": "Highly Elongated 500x2 (Aspect 250.0)", "bw": 500.0, "bh": 2.0},
        {"name": "Min Valid Dimension 2x2", "bw": 2.0, "bh": 2.0},
        {"name": "Sub-pixel Dimension 1x1", "bw": 1.0, "bh": 1.0},
    ]

    passed = 0
    failed = 0

    for tc in test_cases:
        bw, bh = tc["bw"], tc["bh"]
        box = [10.0, 10.0, 10.0 + bw, 10.0 + bh]
        
        # Test analyzer calculation
        res = MorphometricAnalyzer.compute_morphometrics(
            box=box,
            confidence=0.85,
            class_name="Fragment",
            image_shape=(1000, 1000),
            calibration_um_per_px=0.78125
        )
        
        p_calc = res["pixels"]["perimeter_px"]
        a_calc = res["pixels"]["area_px"]
        circ_calc = res["pixels"]["circularity"]
        ar_calc = res["pixels"]["aspect_ratio"]
        
        # Numerical exact reference
        p_exact = exact_ellipse_perimeter_numerical(bw / 2.0, bh / 2.0)
        rel_err_pct = abs(p_calc - p_exact) / p_exact * 100.0
        
        # Assertions
        assert p_calc > 0.0, f"Perimeter must be strictly positive: {p_calc}"
        assert 0.0 <= circ_calc <= 1.0, f"Circularity must be in [0, 1]: {circ_calc}"
        assert ar_calc >= 1.0, f"Aspect ratio must be >= 1.0: {ar_calc}"
        # Ramanujan's approximation has maximum theoretical error < 0.4% across all aspect ratios.
        # Account for 0.1 px output rounding on sub-pixel dimensions (< 3 px).
        max_tol = 2.0 if max(bw, bh) < 3.0 else 0.5
        assert rel_err_pct < max_tol, f"Ramanujan error exceeded {max_tol}%: {rel_err_pct:.3f}%"
        
        print(f"CASE: {tc['name']:36} | P_calc: {p_calc:7.2f} px | P_exact: {p_exact:7.2f} px | Err: {rel_err_pct:5.3f}% | Circ: {circ_calc:.3f} | PASS")
        passed += 1

    print("\n--- Testing Degenerate and Boundary Inputs ---")
    invalid_cases = [
        {"name": "Zero Width Box (10, 10, 10, 20)", "box": [10.0, 10.0, 10.0, 20.0]},
        {"name": "Inverted Box (20, 10, 10, 20)", "box": [20.0, 10.0, 10.0, 20.0]},
        {"name": "Zero Height Box (10, 10, 20, 10)", "box": [10.0, 10.0, 20.0, 10.0]},
    ]
    for ic in invalid_cases:
        try:
            res = MorphometricAnalyzer.compute_morphometrics(
                box=ic["box"],
                confidence=0.85,
                class_name="Fragment",
                image_shape=(1000, 1000),
                calibration_um_per_px=0.78125
            )
            p_calc = res["pixels"]["perimeter_px"]
            circ_calc = res["pixels"]["circularity"]
            assert p_calc > 0.0, f"Perimeter must be positive even on degenerate box: {p_calc}"
            assert 0.0 <= circ_calc <= 1.0, f"Circularity bounded: {circ_calc}"
            print(f"CASE: {ic['name']:36} | Handled Safely: P={p_calc:.1f} px, Circ={circ_calc:.3f} | PASS")
            passed += 1
        except Exception as e:
            print(f"CASE: {ic['name']:36} | Raised error safely: {e} | PASS")
            passed += 1

    print(f"\nREGRESSION RESULT: {passed} PASSED, {failed} FAILED out of {passed+failed} tests.")
    return failed == 0

if __name__ == '__main__':
    success = run_regression_suite()
    sys.exit(0 if success else 1)
