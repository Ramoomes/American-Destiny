"""Derive a short, release-specific handoff from verified inventory tables."""
import csv, gzip, json
from collections import Counter
from pathlib import Path

def write(out):
    def rows(name):
        op = gzip.open if name.endswith('.gz') else open
        with op(out/name, 'rt', encoding='utf8', newline='') as f:
            return list(csv.DictReader(f,delimiter='\t'))
    counts=json.loads((out/'counts.json').read_text())
    archives=rows('archives.tsv');defs=rows('definitions.tsv');fdelta=rows('file-delta.tsv')
    fd=rows('effect-delta.tsv.gz'); contracts=rows('contracts.tsv');sd=rows('state-changes.tsv');gd=rows('gate-delta.tsv.gz')
    output=['# Изменения v2.2 → v2.3 по содержимому игровых ZIP','',
        'Основание: контрольные суммы самих архивов, их CRC, оригинальные игровые скрипты и попарная побайтовая сверка EN/RU для каждого издания. Не игровое тестирование и не архитектура v2.4.','',
        '| Издание | Миссии | Решения | События | Модификаторы | Scripted triggers | Флаги/переменные (мест употребления) | Блоки эффектов |',
        '|---|---:|---:|---:|---:|---:|---:|---:|']
    for ed in ('Safe','Experimental'):
        c=counts[ed];output+=['| '+' | '.join([ed,*[f"{c['prior'].get(k,0)} → {c['current'].get(k,0)}" for k in ('mission','decision','event','modifier','scripted_trigger')],f"{c['state_symbols']} ({c['state_sites']})",str(c['effect_blocks'])])+' |']
    output+=['','### Что перенести из G08 и что пересверить','']
    for ed in ('Safe','Experimental'):
        c=counts[ed]; ds=[d for d in defs if d['edition']==ed]; fl=[d for d in sd if d['edition']==ed]
        sub=lambda tab:[d for d in tab if d['edition']==ed]
        e=Counter(d['kind'] for d in sub(fd)); bychg=Counter((d['kind'],d['delta']) for d in ds if d['delta']!='identical')
        ng=sum(1 for r in gd if r['edition']==ed)
        output += [f'**{ed}.**', '',
                '* Отличия объявлений: '+('; '.join(f'{a}/{b}: {n}' for (a,b),n in sorted(bychg.items())) or 'нет')+'.',
                f'* Изменённых верхнеуровневых условий (доступность, событие, предпосылка или подсветка): {ng}; пары условий с путями и строками в [gate-delta.tsv.gz](gate-delta.tsv.gz).',
                '* Ветви выдачи/расходов с изменившимся полным телом: '+('; '.join(f'{k}: {v}' for k,v in sorted(e.items())) or 'нет')+'. Национальные и провинциальные эффекты, расход и будущие события перечислены отдельно в [дельте эффектов](effect-delta.tsv.gz).',
                '* Сопоставление операций с флагами и переменными: '+str(len(fl))+' строк разницы множества (не число новых флагов). Расчёт различает контекст и значение, но не моделирует движок.',
                '* Конгресс: '+ '; '.join(d['finding'].split(' (')[0]+': '+d['actual']+' дней' for d in sub(contracts) if d['finding'].startswith('Congress '))+'. '
                +'Шкалы: '+'; '.join(d['finding'].split(' uses:')[0]+': '+d['actual'] for d in sub(contracts) if ' uses: ' in d['finding'])+'.',
                '* Скриптовые операции передачи провинции в телах эффектов: cede_province='+str(c['mechanic_op_counts'].get('cede_province',0))+', secede_province='+str(c['mechanic_op_counts'].get('secede_province',0))+'. Это количество мест в коде, не число реальных передач.','']
        output+=['Объявления с изменениями помимо картинки, простых подсказок или раскладки по файлам (имена перечислены для поиска исходной ветви):','']
        groups={}
        for d in ds:
            if d['delta'] in ('identical','art_only','presentation_only','layout_or_prerequisites'):continue
            groups.setdefault((d['current_path'] or d['old_path'],d['kind']),[]).append(d['id'])
        for (p,k),ids in sorted(groups.items()):
            output.append(f'* `{p}`, {k}: '+', '.join('`'+i+'`' for i in sorted(ids))+'.')
        if not groups:output+=['Таких изменений нет.']
        output.append('')
    # Examples use the actual two packed effects, not a maintained duplicate of their values.
    output+=['### Как читать причинные изменения','',
        'Выборки ниже приведены только если тело действительно различается. Полные эффекты показывают, что получает игрок, при каком условии и как исключается повтор. Простая строка custom_tooltip сама по себе не прибавляет ресурс.','']
    chosen=('ad_g2_federal_act','ad_v12_conscience_act','ad_blue_water_fleet','ad_civil_rights','ad_ext_buttonwood_exchange')
    for ident in chosen:
        vals=[r for r in fd if r['edition']=='Safe' and r['id']==ident and r['branch']=='effect']
        for r in vals:
            output+=['**'+ident+'** — `'+r['new_path']+':'+r['new_line']+'`.','',
                '• v2.2: `'+r['old_expression']+'`','',
                '• v2.3: `'+r['new_expression']+'`','']
    output+=['### Издания и файлы','',
        '| ZIP v2.3 | SHA-256 | Элементы v2.2→v2.3 | Новые / изменённые / удалённые файлы |',
        '|---|---|---:|---:|']
    for r in archives:
        delta=Counter(d['status'] for d in fdelta if d['profile']==r['profile'])
        output.append(f"| {r['profile']} | `{r['new_sha256']}` | {r['old_members']} → {r['new_members']} | {delta['added']} / {delta['changed']} / {delta['removed']} |")
    output+=['','Полный перечень [путей/хешей](file-delta.tsv), [определений](definitions.tsv), [операций состояния](state-uses.tsv.gz), [мест изменения](state-changes.tsv), [тела модификаторов](modifier-bodies.tsv), [контрактов](contracts.tsv) и [зависимостей](references.tsv.gz). Для сохранений, локальной установки GEKS, действующих DLC и отображения GUI машинные таблицы не заменяют будущую проверку в EU4.',
    '', 'Порядок продолжения, H01–H12 и нерешённый выбор P1/P2/P3 — в [паспорте](../README.md).']
    (out/'SUMMARY.md').write_text('\n'.join(output)+'\n',encoding='utf8')
