// The standalone Pages build embeds its own copies. The live app requests local assets on demand.
export function asset(path:string):string {
 return (globalThis as {__hzAssets?:Record<string,string>}).__hzAssets?.[path] || path;
}
