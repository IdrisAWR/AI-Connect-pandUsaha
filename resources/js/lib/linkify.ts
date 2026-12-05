// With a scheme, with www, or a bare Indonesian/.com domain such as oss.go.id (not the domain part of an email).
const LINK = /(https?:\/\/[^\s<>"]+|(?<![@\w./-])(?:www\.[^\s<>"]+|(?:[a-z0-9-]+\.)+(?:id|com)(?![\w-])(?:\/[^\s<>"]*)?))/gi;

/** Splits text into plain parts and links. Only http(s) hrefs can come out, so model text cannot inject other schemes. */
export function linkify(text: string): { text: string; href?: string }[] {
    return text.split(LINK).flatMap((part, i) => {
        if (i % 2 === 0) return part ? [{ text: part }] : [];

        // Sentence punctuation and closing brackets are not part of the address.
        const url = part.replace(/[.,;:!?)\]}'*]+$/, '');
        const rest = part.slice(url.length);

        return [{ text: url, href: /^https?:/i.test(url) ? url : `https://${url}` }, ...(rest ? [{ text: rest }] : [])];
    });
}
