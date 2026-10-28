## Seeded random generator for the simulation (xoshiro128**).
##
## All math stays inside 32 bits, and every product stays below 2^63, so the
## results are the same on every platform. Never use the global randf() or
## randi() for gameplay.
extends RefCounted

const M32 := 0xFFFFFFFF

var s0 := 0
var s1 := 0
var s2 := 0
var s3 := 0


func _init(seed: int) -> void:
	var z := seed & M32
	s0 = _mix(z)
	s1 = _mix(z + 0x6C8E9CF5)
	s2 = _mix(z + 0x2545F491)
	s3 = _mix(z + 0x7F4A7C15)
	if (s0 | s1 | s2 | s3) == 0:
		s0 = 1


## 32-bit multiply without 64-bit overflow.
static func mul32(a: int, b: int) -> int:
	return ((a * (b & 0xFFFF)) + (((a * (b >> 16)) & 0xFFFF) << 16)) & M32


## murmur3 finalizer: spreads one seed into independent state words.
static func _mix(v: int) -> int:
	var h := v & M32
	h ^= h >> 16
	h = mul32(h, 0x85EBCA6B)
	h ^= h >> 13
	h = mul32(h, 0xC2B2AE35)
	h ^= h >> 16
	return h


static func _rotl(x: int, k: int) -> int:
	return ((x << k) | (x >> (32 - k))) & M32


func next_u32() -> int:
	var result := (_rotl((s1 * 5) & M32, 7) * 9) & M32
	var t := (s1 << 9) & M32
	s2 ^= s0
	s3 ^= s1
	s1 ^= s2
	s0 ^= s3
	s2 ^= t
	s3 = _rotl(s3, 11)
	return result


## Integer in [lo, hi] (both included).
func range_int(lo: int, hi: int) -> int:
	if hi <= lo:
		return lo
	return lo + next_u32() % (hi - lo + 1)


## True with probability p / 1000.
func chance(p_milli: int) -> bool:
	return next_u32() % 1000 < p_milli


func shuffle(arr: Array) -> void:
	for i in range(arr.size() - 1, 0, -1):
		var j := next_u32() % (i + 1)
		var tmp = arr[i]
		arr[i] = arr[j]
		arr[j] = tmp


func pick(arr: Array):
	return arr[next_u32() % arr.size()]
