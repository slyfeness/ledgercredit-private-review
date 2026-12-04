"""Input gate for a future real rollout adapter. No dataset is opened implicitly."""


def validate_task(task,allowed_ids,excluded_ids):
    if task.get('split') not in {'train','dev'}:raise ValueError('test/unknown split forbidden')
    if not task.get('split_proof'):raise ValueError('recorded split provenance required')
    if task['query_id'] not in allowed_ids or task['query_id'] in excluded_ids:raise ValueError('task not explicitly allowed or excluded')
    if not task.get('dataset') or not task.get('question'):raise ValueError('task metadata missing')
    return task
