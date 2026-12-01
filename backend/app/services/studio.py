def build_prompt(draft):
    style = "semi-realistic storybook illustration" if draft[
        "style"] == "semi-realistic" else "photorealistic children's storybook portrait"
    return (
        "BOOKTIMES — CHARACTER REFERENCE, FIRST APPROVAL STAGE\n\n"
        "Use the attached guardian-authorized reference photograph. Create one child character reference "
        f"in a {style} style, with a simple off-white background. "
        "Preserve recognizable facial identity, age, skin tone, hair length, hairstyle and hair color. "
        "Use natural proportions and a friendly expression. Do not add text or invent accessories. "
        "Do not age the child up. This is an identity reference for approval, not a finished book page.\n\n"
        "Review likeness and hair carefully before uploading the result. After customer approval, "
        "use this approved reference consistently in every page. When editing a supplied template page, "
        "preserve the original scene and all pixels outside the authorized character region."
    )
