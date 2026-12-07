const supportEmail = "7stechnolab@gmail.com";

export function SupportEmail() {
    return <a href={`mailto:${supportEmail}`}>Support · {supportEmail}</a>;
}
