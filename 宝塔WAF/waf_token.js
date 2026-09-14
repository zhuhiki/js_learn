// ============================================================
// waf_token.js —— 宝塔WAF(btwaf)滑块 value 计算器 (供 Python 调用)
// 站点: www.alighting.cn
//
// 职责: 只做纯计算, 不发任何 HTTP 请求 (HTTP 全部由 Python 端统一负责,
//       避免 node 与 python 请求链路差异导致的"是否被拦"误判)。
//
// 用法:
//   node waf_token.js <bt_value>
//     stdin 也可: echo <bt_value> | node waf_token.js
//   输出一行 JSON:
//     成功: {"ok":true,"value":"<32hex>","bt_value":"..."}
//     失败: {"ok":false,"error":"..."}
//
// 算法: value = MD5( transform(bt_value) )
//   transform(s): 对每个字符取 charCodeAt 再 +1, 把这些数字直接字符串拼接
//   例: '6'(54)->55, 'b'(98)->99  =>  "5599..."  再整体 MD5
// ============================================================
const crypto = require('crypto');

function md5(s) { return crypto.createHash('md5').update(s).digest('hex'); }
function transform(s) {
  let r = '';
  for (let i = 0; i < s.length; i++) r += (s.charCodeAt(i) + 1);
  return r;
}
function calcValue(bt_value) { return md5(transform(bt_value)); }

function readBtValue() {
  const arg = process.argv[2];
  if (arg && /^[0-9a-fA-F]{8,}$/.test(arg.trim())) return arg.trim();
  // 退化: 从 stdin 读
  try {
    const s = require('fs').readFileSync(0, 'utf8').trim();
    if (s) return s;
  } catch (e) {}
  return arg ? arg.trim() : '';
}

(function () {
  try {
    const bt_value = readBtValue();
    if (!bt_value) throw new Error('未提供 bt_value (作为第一个命令行参数或 stdin)');
    const value = calcValue(bt_value);
    process.stdout.write(JSON.stringify({ ok: true, value, bt_value }));
  } catch (e) {
    process.stdout.write(JSON.stringify({ ok: false, error: e.message }));
    process.exitCode = 1;
  }
})();

console.log(calcValue("389568c894563e7e475b1f3d47117e62"))