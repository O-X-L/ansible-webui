// base-prefix the app is served under (injected via base.html <meta name="aw-base-path">)
function getBasePath(): string {
    try {
        const el = document.querySelector('meta[name="aw-base-path"]');
        return el ? (el.getAttribute('content') || '') : '';
    } catch {
        return '';
    }
}

export function baseUrl(path: string): string {
    return `${getBasePath()}${path}`;
}
