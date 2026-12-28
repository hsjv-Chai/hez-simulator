// The standalone Pages build embeds its own copies. The live app requests local assets on demand.
export const onPages=!!(globalThis as {__hzAssets?:Record<string,string>}).__hzAssets;
export const uploadHome=onPages?'./':'/';
export const progressURL=onPages?'?progress=1':'/progress';
export const privacyURL=onPages?'?privacy=1':'/privacy';
export function asset(path:string):string {
 return (globalThis as {__hzAssets?:Record<string,string>}).__hzAssets?.[path] || path;
}
