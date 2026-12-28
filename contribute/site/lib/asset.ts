// Both Pages builds embed their maps. Only the mobile build fetches static mesh packs.
export const onPages=!!(globalThis as {__hzAssets?:Record<string,string>}).__hzAssets;
export const uploadHome=onPages?'./':'/';
export const progressURL=onPages?'?progress=1':'/progress';
export const privacyURL=onPages?'?privacy=1':'/privacy';
export function asset(path:string):string {
 return (globalThis as {__hzAssets?:Record<string,string>}).__hzAssets?.[path] || path;
}
