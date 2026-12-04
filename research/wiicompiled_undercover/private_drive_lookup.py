"""Resolve stale owner file IDs without publishing originals or changing grants."""


class DriveLookupError(ValueError):
    pass


def resolve_original_ids(service, expected):
    """Use only visible, exact-name, exact-size, exact-SHA256 binary matches.

    The authenticated API's returned digest is a filter, not authentication:
    the existing staging function still verifies each complete payload.
    Refuse ambiguous copies; never enumerate unrelated files.
    """
    result = {}
    for kind, (name, size, digest) in expected.items():
        if not name or "'" in name or '\\' in name:
            raise DriveLookupError('unsupported exact-name query')
        token, matches = None, set()
        for _ in range(10):
            args = dict(q=f"name = '{name}' and trashed = false",
                        fields='nextPageToken,files(id,name,size,sha256Checksum,mimeType)',
                        pageSize=100, supportsAllDrives=True, includeItemsFromAllDrives=True)
            if token:
                args['pageToken'] = token
            page = service.files().list(**args).execute(num_retries=3)
            for f in page.get('files', []):
                if (f.get('name') == name and str(f.get('size')) == str(size)
                        and f.get('sha256Checksum') == digest
                        and not str(f.get('mimeType', '')).startswith('application/vnd.google-apps.')
                        and isinstance(f.get('id'), str) and f['id']):
                    matches.add(f['id'])
            token = page.get('nextPageToken')
            if not token:
                break
        else:
            raise DriveLookupError('too many exact-name result pages')
        if len(matches) != 1:
            raise DriveLookupError('no unique authenticated original match')
        result[kind] = matches.pop()
    if len(set(result.values())) != len(result):
        raise DriveLookupError('duplicate identity')
    return result


def stage_with_lookup(service, ids, output, stage_images, expected):
    """Try configured IDs first; recover only from unavailable IDs.

    Never bypass wrong-size or digest failures, network errors, or an
    existing private output directory. stage_images owns cleanup on error.
    """
    if set(ids) == set(expected) and all(ids.values()):
        try:
            stage_images(service, ids, output)
            return
        except Exception as exc:
            if getattr(getattr(exc, 'resp', None), 'status', None) not in (403, 404):
                raise
            if output.exists():
                raise
    resolved = resolve_original_ids(service, expected)
    stage_images(service, resolved, output)
