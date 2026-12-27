"""Exact-in constant-product pricing in atomic units."""
from dataclasses import dataclass
import re

BPS = 10_000
QUOTE_TTL = 30
MAX_SLIPPAGE_BPS = 5_000
UINT256_LIMIT = 1 << 256
AMOUNT = re.compile(r"(0|[1-9][0-9]{0,77})(?:\.([0-9]{1,18}))?")


class QuoteError(ValueError):
    def __init__(self, code, message, status=422):
        self.code, self.status = code, status
        super().__init__(message)


@dataclass(frozen=True)
class Asset:
    symbol: str
    denom: str
    decimals: int

    @property
    def scale(self):
        return 10 ** self.decimals

    def parse(self, amount):
        match = AMOUNT.fullmatch(amount) if isinstance(amount, str) else None
        fraction = (match[2] or "") if match else ""
        if match is None or len(fraction) > self.decimals:
            raise QuoteError("invalid_amount", f"Use a decimal string with up to {self.decimals} decimal places for {self.symbol}.")
        units = int(match[1]) * self.scale + int(fraction.ljust(self.decimals, "0") or "0")
        if not units:
            raise QuoteError("invalid_amount", "The amount must be positive.")
        if units >= UINT256_LIMIT:
            raise QuoteError("invalid_amount", "The amount exceeds the chain integer range.")
        return units

    def format(self, units):
        return ratio(units, self.scale, self.decimals)


TGT = Asset("TGT", "utgt", 6)
USDX = Asset("USDX", "uusdx", 6)


@dataclass(frozen=True)
class Market:
    base: Asset
    quote: Asset
    fee_bps: int = 30

    def __post_init__(self):
        if self.base.denom == self.quote.denom or type(self.fee_bps) is not int or not 0 <= self.fee_bps < BPS:
            raise ValueError("Invalid market configuration")

    @property
    def id(self):
        return f"{self.base.symbol}/{self.quote.symbol}"

    def price(self, base_units, quote_units):
        if base_units <= 0 or quote_units <= 0:
            raise ValueError("A price requires positive amounts")
        numerator = quote_units * self.base.scale
        denominator = base_units * self.quote.scale
        # A nonzero ratio must not display as zero. Keep 18 decimals
        # normally, adding just enough places for an exceptionally low price.
        decimals = max(18, len(str(denominator)) - len(str(numerator)))
        if numerator * 10 ** decimals < denominator:
            decimals += 1
        return ratio(numerator, denominator, decimals)


@dataclass(frozen=True)
class Pool:
    market: Market
    base_units: int
    quote_units: int

    def __post_init__(self):
        if any(type(n) is not int or not 0 < n < UINT256_LIMIT for n in (self.base_units, self.quote_units)):
            raise ValueError("Pool reserves must be positive uint256 integers")


def ratio(numerator, denominator, decimals=18):
    """Truncate a rational number toward zero, without float or scientific notation."""
    precision = 10 ** decimals
    units = abs(numerator) * precision // denominator
    whole, fractional = divmod(units, precision)
    fraction = f"{fractional:0{decimals}d}".rstrip("0")
    prefix = "-" if numerator < 0 and units else ""
    return prefix + str(whole) + ("." + fraction if fraction else "")


def quote_exact_in(pool, side, amount, slippage_bps, now):
    if side not in ("buy", "sell"):
        raise QuoteError("invalid_side", "Side must be buy or sell.")
    if type(slippage_bps) is not int or not 0 <= slippage_bps <= MAX_SLIPPAGE_BPS:
        raise QuoteError("invalid_slippage", f"slippageBps must be an integer from 0 to {MAX_SLIPPAGE_BPS}.")
    market = pool.market
    buy = side == "buy"
    asset_in, asset_out = (market.quote, market.base) if buy else (market.base, market.quote)
    reserve_in, reserve_out = (pool.quote_units, pool.base_units) if buy else (pool.base_units, pool.quote_units)

    gross = asset_in.parse(amount)
    if reserve_in + gross >= UINT256_LIMIT:
        raise QuoteError("reserve_limit", "This input would exceed the maximum pool reserve.")
    fee = (gross * market.fee_bps + BPS - 1) // BPS
    net = gross - fee
    amount_out = reserve_out * net // (reserve_in + net)
    min_out = amount_out * (BPS - slippage_bps) // BPS
    if not min_out:
        raise QuoteError("amount_too_small", "Input is too small to produce a positive minimum output.")

    # Compare output to the fee-adjusted spot expectation to isolate price impact.
    spot_numerator = reserve_out * net
    impact = (BPS * (spot_numerator - amount_out * reserve_in) + spot_numerator - 1) // spot_numerator
    base_units, quote_units = (amount_out, gross) if buy else (gross, amount_out)
    return {
        "amountOut": asset_out.format(amount_out),
        "minOut": asset_out.format(min_out),
        "fee": asset_in.format(fee),
        "impactBps": impact,
        "price": market.price(base_units, quote_units),
        "expiresAt": now + QUOTE_TTL,
    }
