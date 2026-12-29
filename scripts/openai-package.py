#!/usr/bin/env python3
"""Generate openai/ and openai.zip, or use --check to verify both offline."""

import argparse
import json
import posixpath
import re
import stat
import struct
import unicodedata
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit
from zipfile import ZIP_DEFLATED, BadZipFile, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'openai'
ARCHIVE = ROOT / 'openai.zip'
SCHEMA = 'https://agent-plugins.org/schemas/1.0.0/'
ENDPOINT = 'https://api.hypesports.live/api/mcp'
OAUTH = 'https://api.hypesports.live/oauth/'
AGENT = 'agents/hype.md'
LINK = re.compile(r'(\]\()([^\s)]+)(?=\))')
FORBIDDEN = re.compile(
    r'claude|anthropic|mcp__plugin_hype_hype__|plugin:hype:hype|/hype:|\bMCP_PURCHASE_REQUIRED\b'
    r'|\b(?:purchas\w*|upgrad\w*|paid plans?|pricing|subscriptions?|checkout)\b', re.I)
BOOK_INTRO = ('**Attached files first:** use only the exact sheet the person shares for this request. '
              'If this host cannot read it safely, ask for the needed rows as CSV or a pasted table. Never scan folders.')
PICTURE_HANDOFF = ('Use the Hype app to send the photo. This host does not use the local photo-upload handoff. '
                   'Do not request a signed upload address, start an upload or silently send a text-only substitute. '
                   'If the person explicitly wants text only instead, review the exact words and chat as a new request.')
SENSITIVE = ('Use only the data needed for this request. Never ask for or handle payment-card details, protected health '
             'information, government IDs, or authentication secrets here. If the job needs one of those, use the Hype app.')

# Keep detailed procedures in the source bodies; descriptions select the right workflow.
SHORT = {
    'clubs-and-tournaments': 'Manage Hype Clubs and Tournaments: list, archive, restore or delete Clubs; read or dismiss lifecycle notes; create Tournaments and Club Teams; edit Rules and Overviews; invite or leave Admin roles and remove Club Admins (not Tournament Admins). Invite Teams, answer Tournament entries or game requests, remove or leave a Tournament Team, create single/double elimination brackets and record results, and manage sign-up links. Use for schedule, scores, or "when do we play?" and reading, adding, editing, cancelling, archiving or restoring Tournament games. Team rosters and Staff belong to manage-my-team; League/Division Admins belong to league-staff.',
    'manage-my-team': 'Use for personal Team creation (not Clubs), Team events or practices and whether to notify families, Team rosters, Staff and seasons. Read, add, edit, remove, restore or roll over roster players, including roster sheets, change jersey numbers in bulk, invite coaches or roster parents, resend/cancel Staff invitations, answer Staff invitations and Team parent requests, join or leave a league, and check emergency contacts. Handle Team and League uniform requests, sizes, missing Teams and exports, plus season wrap-ups such as "post our season recap". Clarify unqualified player adds or sheets: players-families owns child profiles and whole guardian-request groups, league-setup owns registrations, and invite-families owns enrollment-list invitations and same-row contacts.',
    'players-families': 'Use for "show my players", "add my kids/children", "add these players to my family" (with or without a sheet), personal player profiles, Overviews, sports, emergency contacts, uniform sizes/number picks, guardians, family/friend offers and Followers. Covers invite, answer, resend, cancel, follow/unfollow or leave; ask to join as a parent, link a player to a registration, whole guardian-request groups, League/Division player lists and League guardian removal. manage-my-team owns rosters and individual Team guardian-request answers; invite-families owns enrollment-list invitations and same-row team contacts; league-setup owns single-registration invitations and import-then-invite. Player erasure stays in the app.',
    'messaging': 'Use for "check my chats", "any unread messages?", "read my team chat", "who is this in my chat?", "tell the team practice moved", photo requests, or starting, adding people to or leaving a group. Owns chat reads, current roles and members, finding/opening direct chats, personal mute/read status, exact reviewed text, editing and deleting own messages, new custom groups, gated additions and caller-only departures. Photos go to the Hype app. Never put contact details, sizes, ratings, absence reasons or children’s private details, documents or payments in group messages, edits or photos; offer the safe rest. catch-up owns notifications, my-feed owns announcements, and manage-my-team owns roster and Staff.',
    'season-schedule': 'Use for "plan our season", round robins, saving a reviewed division schedule with saved Fields or typed places, rescheduling single or multiple shared games, cancellations and undo, listing/answering/withdrawing cancellation requests, or removing and restoring an event on a personal schedule. Also read or record live scores, hand over scoring, turn off an overlay link, and report, confirm, dispute or set final scores. Show division results or standings and games needing scores, or enter several scores at once. Personal schedule visibility belongs here, not manage-my-team; league-setup owns League/Division setup and run-a-draft owns draft schedules.',
    'hype-assistant': 'Use for a request for the Hype assistant itself, a signed-in league or team overview, choosing the right Hype workflow, or reviewing one complete list of proposed Hype changes. Do not use for coding, general sports advice or unrelated requests.',
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def source_skill(text):
    start, header, body = text.split('---\n', 2)
    match = re.fullmatch(r"'(.*)'", re.search(r'^description: (.+)$', header, re.M)[1])
    require(not start and match, 'Expected a single quoted source skill description')
    return match[1].replace("''", "'"), body


def section(text, first, next_heading, new):
    start = text.index(first)
    end = text.index(next_heading, start + len(first))
    return text[:start] + new + '\n\n' + text[end:]


def port(path, text):
    if path == AGENT:
        text = section(text, '- Signed out:', '- Helpers,',
            '- Signed out: use the host’s Hype connection prompt and finish in your browser. Restart expired sign-in from the host and use the newest browser page. Never ask for or use credentials, codes, callback links or tokens.\n'
            '- Reads work, writes absent: a Read only connection may be the reason. Point to Hype Settings → Security → Connected assistants, then reconnect Hype through the host. If access is unavailable, stop and offer https://hypesports.live/support.html. Never change access or repeat calls to get around a refusal.\n'
            '- Load the matching workflow in this conversation without requiring a command. No matching workflow: explain and never improvise writes.')
        text = section(text, '## Tool-version check', '## The person',
            '## Tool-version check\n\nFollow the [tool-version check](../shared/tool-versions.md) for signed-in work.')
        text = re.sub(r'`/hype:([\w-]+)`', r'`\1`', text).replace('Area skills and optional command shortcuts', 'Area skills')
        text = text.replace('chat reads/text sends and one photo with words to a Team or Staff chat as current team staff',
                            'chat reads and text sends (photos go to the Hype app)')
        text = text.replace('Read/Write/Edit only the exact chosen, requested path', 'Use the host’s file tools only on the exact chosen, requested path')
        text = text.replace('No links, folder scans, source imports, moves or data-directed path changes.',
                            'If safe file tools are unavailable, use this conversation only for optional progress, with the person’s agreement. Stop before any work that requires a separate record. No links, folder scans, source imports, moves or data-directed path changes.')
        text = text.replace('Write creates', 'Create a file').replace('Otherwise Edit exact unique entries', 'Otherwise edit exact unique entries')
        text = text.replace('Edit is no lock.', 'Editing is no lock.').replace('then Edit **confirmed', 'then record **confirmed')
    if path == 'shared/tool-versions.md':
        text = section(text, "Hype's tools changed.", 'Do not recurse:',
            'Hype’s tools changed. Reconnect Hype in your host’s connected tools settings. If the current package is no longer supported, use the latest Hype package before reconnecting. Follow the host’s prompts; do not change the connection yourself. Recheck before resuming. A compatible release never undoes a refusal or an unknown write.')
        text = text.split('\nThe offline checker pins', 1)[0]
    if path == 'shared/own-files.md':
        text = section(text, 'For `.xlsx`', '## Keep files',
            'Use only the file-reading tools the host provides for the exact file the person shares. For a workbook with several sheets, confirm the right sheet. Use cached values only; never run formulas or guess dates. If the host cannot safely read the workbook or the output is incomplete, ask once for just the needed rows and columns as a CSV or pasted table. Export the selected sheet in Excel (Save As → CSV UTF-8), Google Sheets (Download → CSV, current sheet), or Numbers (Export To → CSV). Never scan folders, save an intermediate copy or transfer it elsewhere.')
    if path == 'skills/messaging/SKILL.md':
        text = text.split('## Send one photo with words', 1)[0] + '## Send one photo with words\n\n' + PICTURE_HANDOFF + '\n'
        text = text.replace('The photo workflow below permits only its one returned staging PUT, never other direct access.', '')
    if path == 'skills/messaging/references/photo.md':
        text = '# One chat photo\n\n' + PICTURE_HANDOFF + '\n'
    text = re.sub(r'\*\*Attached files first:\*\*[^\n]+', BOOK_INTRO, text)
    text = re.sub(r'For `\.xlsx`, if a shell.*?Never guess workbook contents or read a neighboring file\.',
        'For `.xlsx`, follow [Read the chosen sheet](../../shared/own-files.md#read-the-chosen-sheet). Do not scan folders or guess missing content.', text)
    text = text.replace('`mcp__plugin_hype_hype__<operation-id>`', 'the operation IDs with the host’s connection prefix')
    text = text.replace('reads, text sends or one photo with words to a Team or Staff chat as current team staff', 'reads or text sends')
    text = re.sub(r'reads, (?:approved )?text sends and one-photo Team/Staff sends as team staff', 'reads and approved text sends', text)
    text = text.replace('other chat photos stay in the app', 'chat photos stay in the app').replace('Other chat photos', 'Chat photos')
    text = text.replace('one exact person-chosen path, Read/Write/Edit only there, one writer: create with Write only after confirmed absence, otherwise Edit exact unique entries and keep all other text, never a full rewrite.',
        'one exact person-chosen file and one writer. Use host file tools only if they can confirm absence before creating it or edit exact entries without overwriting the rest. If no safe file access is available, offer the same-conversation option before review.')
    text = text.replace('**In Claude Code, use only the exact progress-file path the person chose and asked to maintain.**',
        '**Use only the exact progress file the person chose, if the host can safely read and update it. Otherwise stop before review for saving; offer the unsaved plan or hand off to Hype.**')
    text = text.replace('sign-up/pay link', 'sign-up link').replace('sign-uppay-link', 'sign-up-link').replace('Sign-up/pay link', 'Sign-up link')
    text = text.replace('not a paid plan or original-creator status', 'not original-creator status')
    if path == 'skills/clubs-and-tournaments/references/tools.md':
        text = text.replace('## Shared sign-up link\n', '## Shared sign-up link\n\nOnly handle non-commercial registration links. If a link takes people to buy or pay, do not set, show or open it here. Confirm the purpose with the person rather than fetching it.\n')
    return text.rstrip() + '\n'


def portable_files():
    original = json.loads((ROOT / '.claude-plugin/plugin.json').read_text(encoding='utf-8'))
    author = original['author']['name']
    icon = original['icon']
    manifest = {'$schema': SCHEMA + 'plugin.schema.json', **{key: original[key] for key in (
        'name', 'version', 'description', 'author', 'homepage', 'repository', 'license', 'keywords')},
        'extensions': {'com.openai': {'interface': {
            'displayName': 'Hype Sports', 'shortDescription': 'Manage leagues, teams, seasons',
            'longDescription': 'Manage leagues, teams, schedules, drafts and updates with your own Hype account. See the proposed changes before you approve them.',
            'developerName': author, 'category': 'Productivity',
            'capabilities': ['Read your Hype information', 'Review and approve requested changes'],
            'websiteURL': original['homepage'], 'supportURL': original['supportUrl'],
            'privacyPolicyURL': original['privacyPolicyUrl'], 'termsOfServiceURL': original['termsOfServiceUrl'],
            'logo': icon, 'composerIcon': icon,
            'defaultPrompt': ['What is on my team’s schedule?', 'Show my roster for this season.', 'What did I miss?'],
        }}}}
    require(json.loads((ROOT / '.mcp.json').read_text(encoding='utf-8'))['mcpServers']['hype']['url'] == ENDPOINT,
            'The Hype MCP endpoint changed; confirm the directory configuration')
    # The front door URLs and DCR mode are provisional until the sign-in cutover.
    mcp = {'$schema': SCHEMA + 'mcp.schema.json', 'mcpServers': {'hype': {
        'type': 'streamable-http', 'url': ENDPOINT, 'extensions': {'com.openai': {'auth': {
            'type': 'oauth', 'authorizationUrl': OAUTH + 'authorize', 'tokenUrl': OAUTH + 'token',
            'client': {'mode': 'dcr'}, 'registrationUrl': OAUTH + 'register',
        }}},
    }}}
    files = {name: (json.dumps(data, ensure_ascii=False, indent=2) + '\n').encode() for name, data in
             (('plugin.json', manifest), ('mcp.json', mcp))}
    files.update({name: (ROOT / name).read_bytes() for name in (icon[2:], 'LICENSE')})
    source = {str(path.relative_to(ROOT)): path.read_text(encoding='utf-8') for folder in ('skills', 'shared')
              for path in (ROOT / folder).rglob('*.md')}
    source[AGENT] = (ROOT / AGENT).read_text(encoding='utf-8')
    entries = {PurePosixPath(name).parent.name: name for name in source if name.endswith('/SKILL.md')}
    require(len(entries) == sum(name.endswith('/SKILL.md') for name in source) and 'hype-assistant' not in entries,
            'Unexpected nested or conflicting source SKILL.md')
    for command in re.findall(r'`/hype:([\w-]+)`', source[AGENT]):
        require(command in entries, f'Missing source skill for {command}')
    entries['hype-assistant'] = AGENT
    for skill, entry in sorted(entries.items()):
        prefix = f'skills/{skill}/'
        queue = [entry, *(path for path in sorted(source) if path.startswith(prefix) and path != entry)]

        def destination(path):
            if path == entry:
                return prefix + 'SKILL.md'
            if path.startswith(prefix):
                return path
            # Directory import bundles skills individually: keep linked material inside each skill.
            return prefix + 'references/bundled/' + path.replace('/SKILL.md', '/workflow.md')

        for path in queue:
            output = destination(path)
            if output in files:
                continue
            desc, text = source_skill(source[path]) if path == AGENT or path.endswith('/SKILL.md') else ('', source[path])
            text = port(path, text)

            def relocate(match):
                link = urlsplit(match[2])
                if link.scheme or link.netloc or not link.path:
                    return match[0]
                target = posixpath.normpath(posixpath.join(posixpath.dirname(path), link.path))
                require(target in source, f'{path}: link target is not in the package source: {target}')
                queue.append(target)
                local = posixpath.relpath(destination(target), posixpath.dirname(output))
                return match[1] + local + ('#' + link.fragment if link.fragment else '')

            text = LINK.sub(relocate, text)
            if path == entry:
                desc = SHORT.get(skill, re.sub(r'An attached \.xlsx .*?; never ls or find\. ', '', desc))
                desc = desc.replace('reads, text sends and one-photo Team/Staff sends as team staff; other chat photos',
                                    'reads and text sends; chat photos')
                text = f'---\nname: {skill}\ndescription: {json.dumps(desc, ensure_ascii=False)}\n---\n\n{SENSITIVE}\n\n' + text.lstrip()
            files[output] = text.encode()
        title = skill.replace('-', ' ').capitalize()
        dep = ('dependencies:\n  tools:\n    - type: "mcp"\n      value: "hype"\n'
               '      description: "Use the signed-in Hype Sports connection."\n'
               f'      transport: "streamable_http"\n      url: "{ENDPOINT}"\n')
        # Navigation and legal links can work without sign-in.
        if skill in ('find-in-hype', 'terms-and-privacy'):
            dep = ''
        files[prefix + 'agents/openai.yaml'] = (
            f'interface:\n  display_name: "{title}"\n  short_description: "{title} in Hype"\n{dep}').encode()
    return files


def bounded(value, limit):
    return isinstance(value, str) and bool(value.strip()) and len(value) <= limit


def https_url(value):
    url = urlsplit(value)
    return bounded(value, 1024) and url.scheme == 'https' and url.hostname and not url.username and not url.password


def validate(files):
    manifest = json.loads(files['plugin.json'])
    name = manifest['name']
    require(manifest['$schema'] == SCHEMA + 'plugin.schema.json' and len(name) <= 64
            and re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', name), 'Invalid OpenAI manifest identity')
    require(re.fullmatch(r'(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)', manifest['version'])
            and len(manifest['version']) <= 64, 'Expected a stable release version')
    require(bounded(manifest['description'], 1024) and bounded(manifest['author']['name'], 120), 'Invalid manifest description or author')
    ui = manifest['extensions']['com.openai']['interface']
    for field, limit in (('displayName', 30), ('shortDescription', 30), ('longDescription', 4000), ('developerName', 80)):
        require(bounded(ui[field], limit) and (field == 'longDescription' or '\n' not in ui[field]), f'Invalid listing {field}')
    for field in ('websiteURL', 'supportURL', 'privacyPolicyURL', 'termsOfServiceURL'):
        require(https_url(ui[field]), f'Invalid listing {field}')
    require(ui['category'] == 'Productivity' and len(ui['capabilities']) <= 20
            and all(bounded(item, 120) for item in ui['capabilities']), 'Invalid category or capabilities')
    prompts = ui['defaultPrompt']
    require(len(prompts) <= 3 and len({unicodedata.normalize('NFKC', ' '.join(p.split())).casefold() for p in prompts}) == len(prompts)
            and all(bounded(p, 128) and '\n' not in p and '@' not in p for p in prompts), 'Invalid starter prompts')
    for field in ('logo', 'composerIcon'):
        path = ui[field]
        require(path.startswith('./') and path.endswith('.png'), f'Invalid {field} path')
        image = files[path[2:]]
        require(24 <= len(image) <= 5 * 2**20 and image[:8] == b'\x89PNG\r\n\x1a\n' and image[12:16] == b'IHDR', f'Invalid {field} PNG')
        width, height = struct.unpack('>II', image[16:24])
        require(48 <= width == height <= 4096, f'Invalid {field} dimensions')
    mcp = json.loads(files['mcp.json'])
    require(mcp['$schema'] == SCHEMA + 'mcp.schema.json' and set(mcp['mcpServers']) == {'hype'}, 'Expected one Hype MCP server')
    server = mcp['mcpServers']['hype']
    require(set(server) == {'type', 'url', 'extensions'} and server['url'] == ENDPOINT
            and server['type'] == 'streamable-http', 'Invalid Hype MCP server')
    auth = server['extensions']['com.openai']['auth']
    require(set(auth) == {'type', 'authorizationUrl', 'tokenUrl', 'client', 'registrationUrl'}
            and auth['type'] == 'oauth' and auth['client'] == {'mode': 'dcr'}
            and all(https_url(auth[key]) for key in ('authorizationUrl', 'tokenUrl', 'registrationUrl')), 'Invalid Hype OAuth settings')
    descriptions = {}
    normalized = set()
    references = 0
    for path, data in files.items():
        segments = path.split('/')
        folded = unicodedata.normalize('NFC', path).casefold()
        require(path == path.strip() and '\\' not in path and 1 <= len(segments) <= 20
                and all(part not in ('', '.', '..') for part in segments)
                and folded not in normalized and len(data) <= 100 * 2**20, f'Invalid archive path or size: {path}')
        normalized.add(folded)
        if path.endswith(('.md', '.json', '.yaml')):
            text = data.decode('utf-8')
            require(not FORBIDDEN.search(path + '\n' + text), f'Nonportable or commerce wording: {path}')
        if path.endswith('/SKILL.md'):
            match = re.fullmatch(r'---\nname: ([a-z0-9-]+)\ndescription: (.+)\n---\n(.*)', text, re.S)
            require(len(segments) == 3 and match and match[1] == segments[1] and match[1] not in descriptions
                    and len(f'{name}:{segments[1]}') <= 64 and match[3].strip(), f'Invalid skill header or body: {path}')
            desc = json.loads(match[2])
            require(bounded(desc, 1024), f'Skill description exceeds 1,024 characters or is empty: {path}')
            descriptions[match[1]] = len(desc)
        if path.endswith('.md'):
            for match in LINK.finditer(text):
                link = urlsplit(match[2])
                if link.scheme or link.netloc:
                    continue
                target = posixpath.normpath(posixpath.join(posixpath.dirname(path), link.path)) if link.path else path
                require(target in files and target.split('/')[:2] == segments[:2], f'Missing or out-of-skill link in {path}: {target}')
                if link.fragment:
                    headings = re.findall(r'^#{1,6}\s+(.+?)\s*#*$', files[target].decode(), re.M)
                    ids = {re.sub(r'[^\w\- ]', '', heading.lower()).replace(' ', '-') for heading in headings}
                    require(link.fragment in ids, f'Missing heading in {target}: {link.fragment}')
                references += 1
    require(descriptions and 'hype-assistant' in descriptions, 'Missing skills')
    require(len(files) <= 5000 and sum(map(len, files.values())) <= 512 * 2**20, 'Package exceeds archive limits')
    return len(descriptions), max(descriptions.values()), references


def output_files():
    require(not OUTPUT.is_symlink(), 'Generated folder must not be a link')
    entries = list(OUTPUT.rglob('*'))
    require(not any(path.is_symlink() or not (path.is_file() or path.is_dir()) for path in entries),
            'Generated folder contains a link or special file')
    return {str(path.relative_to(OUTPUT)): path.read_bytes() for path in entries if path.is_file()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    try:
        files = portable_files()
        require(not ARCHIVE.is_symlink(), 'Generated ZIP must not be a link')
        if args.check:
            output = output_files()
            count, longest, references = validate(output)
            require(output == files, 'Generated folder differs from current source; regenerate')
            require(ARCHIVE.stat().st_size <= 100_000_000, 'ZIP exceeds 100 MB')
            with ZipFile(ARCHIVE) as archive:
                require(sorted(archive.namelist()) == sorted(files), 'ZIP members do not match the generated folder')
                for member in archive.infolist():
                    require(stat.S_ISREG(member.external_attr >> 16) and member.file_size == len(files[member.filename])
                            and archive.read(member) == files[member.filename], f'ZIP content differs: {member.filename}')
            print(f'PASS: manifests, auth fields and icons; {count} skills (longest description: {longest}/1024); '
                  f'{references} local links; {len(files)} ZIP files match; no legacy host or commerce wording.')
        else:
            count, _, _ = validate(files)
            require(output_files().keys() <= files.keys(), 'Move the old generated folder aside before regenerating')
            for name, data in files.items():
                path = OUTPUT / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
            with ZipFile(ARCHIVE, 'w') as archive:
                for name, data in sorted(files.items()):
                    member = ZipInfo(name)
                    member.external_attr = (stat.S_IFREG | 0o644) << 16
                    archive.writestr(member, data, compress_type=ZIP_DEFLATED)
            print(f'Built openai/ and openai.zip: {count} skills, {len(files)} files, {ARCHIVE.stat().st_size} ZIP bytes.')
            print('Draft only: confirm the OAuth endpoints and client registration after the sign-in cutover before uploading.')
    except (OSError, ValueError, KeyError, TypeError, BadZipFile) as exc:
        parser.exit(1, f'OpenAI package: {exc}\n')


if __name__ == '__main__':
    main()
