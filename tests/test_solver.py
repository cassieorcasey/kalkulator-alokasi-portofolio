"""Test solver.py. numpy hanya dipakai di sini, sebagai pembanding."""

import random

import numpy as np
import pytest

import solver

RETURN = (0.05, 0.065, 0.12)  # RDPU, SBN, saham


def _matriks_acak(rng, n):
    A = [[rng.uniform(-10, 10) for _ in range(n)] for _ in range(n)]
    b = [rng.uniform(-100, 100) for _ in range(n)]
    return A, b


def test_det3_cocok_dengan_numpy():
    rng = random.Random(1)
    for _ in range(200):
        A, _b = _matriks_acak(rng, 3)
        assert solver.det3(A) == pytest.approx(np.linalg.det(A), rel=1e-8, abs=1e-8)


def test_det3_sistem_portofolio_sama_dengan_rz_dikurang_ry():
    rx, ry, rz = RETURN
    A, _b = solver.build_system(100, 9, 20, rx, ry, rz)
    assert solver.det3(A) == pytest.approx(rz - ry)


def test_det3_menolak_bukan_3x3():
    with pytest.raises(ValueError):
        solver.det3([[1, 2], [3, 4]])


@pytest.mark.parametrize("n", [1, 2, 3, 4, 6])
def test_gauss_cocok_dengan_numpy(n):
    rng = random.Random(n)
    diuji = 0
    while diuji < 100:
        A, b = _matriks_acak(rng, n)
        if np.linalg.cond(A) > 1e6:
            continue
        assert solver.gauss_solve(A, b) == pytest.approx(
            np.linalg.solve(A, b).tolist(), rel=1e-7, abs=1e-7
        )
        diuji += 1


def test_gauss_menukar_baris_saat_pivot_nol():
    assert solver.gauss_solve([[0, 1], [1, 0]], [2, 3]) == [3.0, 2.0]


def test_gauss_tidak_mengubah_input():
    A, b = [[0, 1], [1, 1]], [2, 3]
    solver.gauss_solve(A, b)
    assert A == [[0, 1], [1, 1]]
    assert b == [2, 3]


def test_gauss_matriks_singular():
    with pytest.raises(solver.SingularSystemError):
        solver.gauss_solve([[1, 1], [2, 2]], [1, 2])


@pytest.mark.parametrize("A, b", [([[1, 2]], [1]), ([[1, 0], [0, 1]], [1])])
def test_gauss_menolak_dimensi_salah(A, b):
    with pytest.raises(ValueError):
        solver.gauss_solve(A, b)


@pytest.mark.parametrize(
    "M, E, P",
    [(0, 0, 0), (-1, 0, 0), (100, -1, 5), (100, 100, 5), (100, 120, 5)],
)
def test_input_di_luar_domain(M, E, P):
    with pytest.raises(solver.InvalidInputError):
        solver.allocate(M, P, E, *RETURN)


def test_return_sbn_sama_dengan_saham():
    with pytest.raises(solver.SingularSystemError):
        solver.allocate(100_000_000, 8_000_000, 20_000_000, 0.05, 0.08, 0.08)


@pytest.mark.parametrize("P", [6_199_999, 10_600_001])
def test_target_di_luar_rentang(P):
    with pytest.raises(solver.InfeasibleTargetError) as info:
        solver.allocate(100_000_000, P, 20_000_000, *RETURN)
    assert (info.value.p_min, info.value.p_max) == pytest.approx(
        (6_200_000, 10_600_000)
    )


@pytest.mark.parametrize("M", [1_000_000, 100_000_000, 987_654_321])
@pytest.mark.parametrize("batas", [0, 1])
@pytest.mark.parametrize("urutan", [(0.065, 0.12), (0.12, 0.065)])
def test_target_tepat_di_batas_rentang(M, batas, urutan):
    E = M // 5
    ry, rz = urutan
    P = solver.feasible_range(M, E, 0.05, ry, rz)[batas]
    hasil = solver.allocate(M, P, E, 0.05, ry, rz)
    assert hasil.x + hasil.y + hasil.z == M
    assert min(hasil.x, hasil.y, hasil.z) >= 0
    # Di batas, salah satu dari SBN atau saham kosong (selisih pembulatan 1 rupiah).
    assert min(hasil.y, hasil.z) <= 1


def test_total_alokasi_selalu_sama_dengan_modal():
    rng = random.Random(2026)
    for _ in range(200):
        M = rng.randrange(1_000_000, 10_000_000_000)
        E = rng.randrange(0, M)
        rx = rng.uniform(0.01, 0.05)
        ry = rng.uniform(0.05, 0.08)
        rz = rng.uniform(0.09, 0.20)
        p_min, p_max = solver.feasible_range(M, E, rx, ry, rz)
        P = rng.uniform(p_min, p_max)

        hasil = solver.allocate(M, P, E, rx, ry, rz)

        assert hasil.x + hasil.y + hasil.z == M
        assert min(hasil.x, hasil.y, hasil.z) >= 0
        # Tiap pembulatan menggeser paling banyak 1 rupiah.
        assert abs(hasil.selisih) < 1


def test_peringatan_urutan_return_tidak_lazim():
    assert solver.validate_inputs(100, 20, *RETURN) == []
    assert len(solver.validate_inputs(100, 20, 0.07, 0.065, 0.05)) == 2
