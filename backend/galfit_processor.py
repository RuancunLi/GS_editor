import os
import matplotlib

# Use non-interactive backend to avoid NSException with macOS GUI backends.
matplotlib.use('Agg', force=True)

from galfits import gsutils
import numpy as np
from typing import Any


def _stringify_value(value: Any) -> str:
    if hasattr(value, 'value'):
        value = value.value
    if isinstance(value, np.ndarray):
        return np.array2string(value, precision=6, separator=',')
    return str(value)


def _belongs_to_model(param_key: str, model_name: str) -> bool:
    return (
        param_key == model_name
        or param_key.startswith(f'{model_name}_')
        or param_key.endswith(f'_{model_name}')
        or f'_{model_name}_' in param_key
    )


def _belongs_to_subcomponent(param_key: str, subname: str) -> bool:
    return (
        param_key == subname
        or param_key.startswith(f'{subname}_')
        or param_key.endswith(f'_{subname}')
        or f'_{subname}_' in param_key
    )


def _subname_match(param_key: str, subname: str) -> bool:
    key = param_key.lower()
    sub = str(subname).lower()
    return key.startswith(sub) or key.endswith(sub) or f'_{sub}_' in key or f'_{sub}' in key or f'{sub}_' in key


def _coerce_value(raw_value: str, template: Any) -> Any:
    if isinstance(template, (np.floating, float)):
        return float(raw_value)
    if isinstance(template, (np.integer, int)) and not isinstance(template, bool):
        return int(float(raw_value))
    if isinstance(template, (np.bool_, bool)):
        text = raw_value.strip().lower()
        return text in {'1', 'true', 't', 'yes', 'y'}
    if isinstance(template, np.ndarray):
        text = raw_value.strip()
        if text.startswith('[') and text.endswith(']'):
            text = text[1:-1]
        items = [it.strip() for it in text.split(',') if it.strip()]
        if len(items) == 0:
            return np.array([], dtype=template.dtype)
        return np.array([float(it) for it in items], dtype=template.dtype)
    return raw_value


def _build_parameters_tree(Myfitter) -> list[dict[str, Any]]:
    pardict = dict(getattr(Myfitter, 'pardict', {}) or {})
    varnames = set(str(v) for v in (getattr(Myfitter, 'varnames', []) or []))
    tree = []

    model_list = list(getattr(Myfitter, 'model_list', []) or [])
    mtype_list = list(getattr(Myfitter, 'mtype_list', []) or [])
    node_index = {}

    for idx, model in enumerate(model_list):
        model_name = str(getattr(model, 'name', getattr(model, 'prefix', f'model_{idx}')))
        model_type = str(mtype_list[idx]) if idx < len(mtype_list) else 'unknown'
        node = {
            'model_name': model_name,
            'model_type': model_type,
            'parameters': [],
            'subcomponents': [],
        }

        sub_map = {}
        if model_type == 'galaxy':
            for sub in list(getattr(model, 'subnames', []) or []):
                sub_map[str(sub)] = []

        tree.append(node)
        node_index[model_name] = (node, sub_map)

    global_params = []

    for key, value in pardict.items():
        key_str = str(key)
        if key_str not in varnames:
            continue

        entry = {
            'full_key': key_str,
            'name': key_str,
            'value': _stringify_value(value),
        }

        # First pass: classify by galaxy subcomponent name (bulge/disk/etc.).
        sub_candidates = []
        for model_name, (node, sub_map) in node_index.items():
            if node['model_type'] != 'galaxy':
                continue
            for subname in sub_map:
                if _subname_match(key_str, subname):
                    score = 1
                    if _belongs_to_model(key_str, model_name):
                        score += 2
                    sub_candidates.append((score, model_name, subname))

        if len(sub_candidates) > 0:
            sub_candidates.sort(key=lambda item: item[0], reverse=True)
            _, model_name, subname = sub_candidates[0]
            node, sub_map = node_index[model_name]
            sub_map[subname].append(entry)
            continue

        # Second pass: classify by model name.
        model_candidates = []
        for model_name, (node, sub_map) in node_index.items():
            if _belongs_to_model(key_str, model_name):
                model_candidates.append(model_name)

        if len(model_candidates) > 0:
            model_name = model_candidates[0]
            node, sub_map = node_index[model_name]
            node['parameters'].append(entry)
            continue

        # Final fallback: global bucket.
        global_params.append(entry)

    for model_name, (node, sub_map) in node_index.items():
        for subname, params in sub_map.items():
            params.sort(key=lambda item: item['name'])
            node['subcomponents'].append({'name': subname, 'parameters': params})

        node['parameters'].sort(key=lambda item: item['name'])
    global_params.sort(key=lambda item: item['name'])

    if global_params:
        tree.append({
            'model_name': 'global',
            'model_type': 'global',
            'parameters': global_params,
            'subcomponents': [],
        })

    return tree


def load_fitter_from_lyric(file_path):
    lyric_dir = os.path.dirname(os.path.abspath(file_path))
    old_cwd = os.getcwd()
    os.chdir(lyric_dir)
    try:
        Myfitter, targ, fs = gsutils.read_config_file(file_path, lyric_dir)
        return Myfitter, targ, lyric_dir
    finally:
        os.chdir(old_cwd)


def render_display_image(Myfitter, workplace: str, targ: str) -> str:
    old_cwd = os.getcwd()
    os.chdir(workplace)
    try:
        gsutils.standard_display(Myfitter, workplace, targ)
    finally:
        os.chdir(old_cwd)
    return os.path.join(workplace, f'{targ}image_fit.png')


def apply_parameter_updates(Myfitter, updates: dict[str, str]) -> dict[str, Any]:
    current = dict(getattr(Myfitter, 'pardict', {}) or {})
    allowed = set(str(v) for v in (getattr(Myfitter, 'varnames', []) or []))
    for key, value in (updates or {}).items():
        if key not in current:
            continue
        if key not in allowed:
            continue
        current[key] = _coerce_value(str(value), current[key])

    # Respect requested workflow: recalculate model with edited pardict.
    if hasattr(Myfitter, 'cal_model') and callable(getattr(Myfitter, 'cal_model')):
        Myfitter.cal_model(current)
    else:
        Myfitter.cal_model_image(pardict=current)

    Myfitter.pardict = current
    return current


def build_editor_payload(Myfitter, workplace: str, targ: str) -> dict[str, Any]:
    image_path = render_display_image(Myfitter, workplace, targ)
    sed_image_path = os.path.join(workplace, f'{targ}SED_model.png')
    parameters_tree = _build_parameters_tree(Myfitter)
    nimage = int(getattr(getattr(Myfitter, 'GSdata', None), 'Nimages', 0) or 0)
    return {
        'image_path': image_path,
        'sed_image_path': sed_image_path,
        'has_sed_image': os.path.isfile(sed_image_path),
        'parameters_tree': parameters_tree,
        'nimage': nimage,
    }