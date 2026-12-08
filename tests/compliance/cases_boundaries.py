from common import REJECT

CASES = {
'string_backslash':('let s="\\\\u00e9"; print(len(s), ord(s[0]), s);','6 92 \\u00e9\n'),
'json_surrogate':('let s=chr(34)+chr(92)+"uD83D"+chr(92)+"uDE42"+chr(34); print(json_parse(s));','🙂\n'),
'json_string_roundtrip':('let s=chr(92)+"u00e9"; print(json_parse(json_stringify(s)) == s);','true\n'),
}
# Neighboring cases ensure the fixes cover more than the original examples.
CASES.update({
 'minimum_literal': ('print(-9223372036854775808);', '-9223372036854775808\n'),
 'minimum_abs': ('print(may { abs(-9223372036854775808) } otherwise { err.kind });', 'arithmetic\n'),
 'integer_parse_limits': ('print(may { int("9223372036854775808") } otherwise { err.kind }); print(may { int("-9223372036854775809") } otherwise { err.kind });', 'arithmetic\narithmetic\n'),
 'shared_collection': ('let a=[1]; print([a,a]);', '[[1], [1]]\n'),
 'mutual_cycle': ('let a=[]; let b={}; push(a,b); b.back=a; print(a); print([1]);', '[{"back": <cycle>}]\n[1]\n'),
 'invalid_calls': ('for x in [nil, true, "x", [], {}, 3.0, -1] { print(may { x() } otherwise { err.kind }); }', 'type\n'*7),
 'valid_closure': ('fun make(x) { fun(y) { x+y } } print(make(4)(5));', '9\n'),
 'compound_property': ('let m={x:10}; mut n=0; fun getm() { n+=1; m } getm().x+=5; print(m.x,n);', '15 1\n'),
 'compound_sequence': ('let a=[8]; a[0]*=3; a[0]-=4; a[0]/=2; print(a);', '[10]\n'),
 'compound_order': ('let a=[10]; mut order=""; fun obj() { order+="o"; a } fun idx() { order+="i"; 0 } fun rhs() { order+="r"; a[0]=100; 5 } obj()[idx()]+=rhs(); print(a,order);', '[15] oir\n'),
 'json_invalid_surrogates': ('let q=chr(34); let b=chr(92); for s in ["uD800", "uDC00", "uD800"+b+"u0041", "uZZZZ", "u12"] { print(may { json_parse(q+b+s+q) } otherwise { err.kind }); }', 'parse\n'*5),
 'json_surrogate_roundtrip': ('let x="🙂é中"; print(json_parse(json_stringify(x)) == x);', 'true\n'),
 'float_int_range': ('for x in [1.0e300, -1.0e300, 1.0e19, sqrt(-1.0), 9223372036854775808.0, 1.0e308 * 10.0] { print(may { trunc(x) } otherwise { err.kind }, may { int(x) } otherwise { err.kind }); }', 'arithmetic arithmetic\n'*6),
 'float_int_limits': ('print(trunc(-9223372036854775808.0), int(9223372036854774784.0), int(-2.9), trunc(1.0e18));', '-9223372036854775808 9223372036854774784 -2 1000000000000000000\n'),
 'float_rounding_floats': ('print(floor(1.0e300) == 1.0e300, floor(2.5), ceil(-2.5), round(-2.5), round(2.5), type(floor(3)), int(floor(-2.5)));', 'true 2.0 -2.0 -2.0 3.0 Float -3\n'),
 'int_power_negative_exponent': ('for e in [-1, -2, -63] { for b in [2, 1, -1, 0] { print(may { b ** e } otherwise { err.kind }); } } print(2 ** 0, 0 ** 0, (-3) ** 3, 2.0 ** -1, 2 ** -1.0, may { 2 ** 63 } otherwise { err.kind }, may { (-2) ** 64 } otherwise { err.kind }, (-2) ** 63);', 'arithmetic\n'*12 + '1 1 -27 0.5 0.5 arithmetic arithmetic -9223372036854775808\n'),
 'float_large_mantissa': ('print(100000000000000000000.0 > 1.0);', 'true\n'),
})
FIXTURES = {'module_select.may': 'pub let value=7; pub let other=9;\n'}
CASES['module_selective'] = ('from "module_select.may" import value;\nprint(value);', '7\n')
CASES['module_string_preserved'] = ('import "module_a.may" as a;\nprint("a.value", a.value());', 'a.value 11\n')
CASES['module_shared_name'] = ('import "module_a.may";\nimport "module_b.may";\nprint(value());', REJECT)
CASES['module_selective_hidden'] = ('from "module_select.may" import value;\nprint(other);', REJECT)
CASES['integer_positive_overflow'] = ('print(9223372036854775808);', REJECT)
CASES['integer_negative_overflow'] = ('print(-9223372036854775809);', REJECT)

CASES['module_alias_shadow'] = ('import "module_a.may" as a;\nfun local(a) { a.value } print(local({value:8}),a.value());', '8 11\n')
