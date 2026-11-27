# Portfolio Allocation Calculator

Splits a sum of money between money market funds (RDPU), government bonds (SBN) and stocks so that an annual profit target is met while an emergency fund stays in RDPU.

## Example

Capital Rp100,000,000, 20% emergency fund, default returns, target Rp9,000,000 a year. The program's interface is in Indonesian; this is its real output:

```
Alokasi:
  RDPU         Rp20.000.001   20,0%
  SBN          Rp29.090.909   29,1%
  Saham        Rp50.909.090   50,9%
  Total       Rp100.000.000

Target profit    Rp9.000.000
Estimasi profit  Rp8.999.999,93  (selisih -Rp0,07)
```

`Saham` is stocks and `selisih` is the gap between the estimate and the target. A period separates thousands and a comma marks decimals.

## Run

Python 3.10 or newer.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python cli.py
```

Amounts can be typed as `100.000.000`, `Rp 100.000.000` or `100000000`, percentages as `6,5` or `6.5`. Press Enter to accept a default return.

## The model

With x in RDPU, y in SBN and z in stocks, the three requirements are three linear equations:

$$
\begin{bmatrix} 1 & 1 & 1 \\ r_x & r_y & r_z \\ 1 & 0 & 0 \end{bmatrix}
\begin{bmatrix} x \\ y \\ z \end{bmatrix} =
\begin{bmatrix} M \\ P \\ E \end{bmatrix}
$$

M is the capital, P the target profit, E the emergency fund, and the r values are estimated net annual returns.

## Design decisions

- **Feasible range first.** No allocation is negative only when the target lies between $r_x E + (M - E)\min(r_y, r_z)$ and $r_x E + (M - E)\max(r_y, r_z)$. The program shows this range before asking for a target and rejects targets outside it.
- **Singular case rejected early.** $\det(A) = r_z - r_y$, so the system cannot be solved when bonds and stocks return the same. Returns closer than 0.01 percentage points are refused.
- **Rounding keeps the total exact.** SBN and stocks are rounded down to whole rupiah and the remainder goes to RDPU.
- **Solver separate from interface.** `solver.py` has no `print`, `input` or NumPy. Its Gaussian elimination uses partial pivoting.

## Limitations

- The result is only as good as the assumed returns. Stocks can return far less, or lose money. This is a simulation, not investment advice.
- With capital of several billion rupiah or more, a target at the very edge of the range can crash with an `AssertionError`, because floating-point error exceeds a fixed tolerance.
- Purchase units, such as stock lots or minimum SBN multiples, are ignored.

## Tests

```bash
pytest              # all tests
pytest -k gauss     # Gaussian elimination only
```

`tests/test_solver.py` compares `det3` and `gauss_solve` with NumPy on random matrices, checks targets exactly at the range limits, and checks that 200 random inputs allocate exactly the capital. `tests/test_cli.py` runs full CLI sessions with simulated input.

## License

[MIT](LICENSE)
