# -*- coding: utf-8 -*-
"""
第16小组 网站流量日志数据分析报表系统
Flask + PyEcharts + ECharts + PyMySQL + Pandas
数据来源：MySQL logdb_WeblogTeam16（由实验六 Sqoop 从 Hive 导出）
"""
import pymysql
from flask import Flask, Response, jsonify, render_template, request
from pyecharts import options as opts
from pyecharts.charts import Bar, Line, Pie

app = Flask(__name__, static_folder='static', static_url_path='/static')

DB_CONFIG = dict(
    host='127.0.0.1',
    port=3306,
    user='root',
    password='root',
    database='logdb_WeblogTeam16',
    charset='utf8mb4',
    cursorclass=pymysql.cursors.DictCursor,
)

CHART_LIST = [
    {'key': 'pv', 'name': '页面浏览量 PV', 'kind': '折线图',
     'desc': '按请求日期统计每日页面浏览量（PV），反映网站整体访问规模与访问趋势。'},
    {'key': 'uip', 'name': '独立 IP 数 UIP', 'kind': '柱状图',
     'desc': '按日期统计一天内访问网站的不同独立 IP 个数（COUNT(DISTINCT ip)）。'},
    {'key': 'br', 'name': '跳出率 BR', 'kind': '复杂折线图',
     'desc': '每日仅访问一个页面便离开的访问次数占全部访问次数的比例，并叠加 5 日移动平均线。'},
    {'key': 'nip', 'name': '新增 IP 数 NIP', 'kind': '柱状图',
     'desc': '按日期统计首次访问网站的新增 IP 数量，通过窗口函数 ROW_NUMBER() 识别。'},
    {'key': 'time', 'name': '用户每小时 PV', 'kind': '柱状图',
     'desc': '将 2026 年 11 月全部日期的每小时 PV 按小时汇总，展示用户一天内的访问高峰分布。'},
    {'key': 'source', 'name': '用户来源域名', 'kind': '饼图',
     'desc': '按来源域名 referer_domain 统计访问次数占比，可按日期筛选查看每天或全月汇总的来源分布。'},
    {'key': 'browser', 'name': '用户访问设备（浏览器）', 'kind': '复杂折线图',
     'desc': '将 476 种 user_agent 归类为 IE、QQ 浏览器、Chrome、搜狗浏览器、Edge 等，按天展示各类浏览器访问量趋势。'},
]

PALETTE = ['#2563eb', '#0ea5e9', '#f59e0b', '#14b8a6', '#8b5cf6', '#ef4444', '#ec4899', '#eab308', '#64748b']


def query(sql, args=None):
    conn = pymysql.connect(**DB_CONFIG)
    try:
        with conn.cursor() as cur:
            cur.execute(sql, args or ())
            return cur.fetchall()
    finally:
        conn.close()


def base_chart(cls, page_title):
    return cls(init_opts=opts.InitOpts(width='100%', height='640px', bg_color='#ffffff', page_title=page_title,
                                       animation_opts=opts.AnimationOpts(animation=False)))


def title_opts(title, subtitle):
    return opts.TitleOpts(
        title=title,
        subtitle=subtitle,
        pos_left='center',
        pos_top='2%',
        title_textstyle_opts=opts.TextStyleOpts(font_size=20, font_weight='bold', color='#0f172a'),
        subtitle_textstyle_opts=opts.TextStyleOpts(font_size=12, color='#64748b'),
    )


def classify_browser(ua):
    u = (ua or '').lower()
    if 'lbbrowser' in u:
        return 'LBBROWSER'
    if 'qqbrowser' in u:
        return 'QQ浏览器'
    if 'metasr' in u:
        return '搜狗浏览器'
    if 'edge/' in u:
        return 'Edge'
    if 'trident/' in u or 'msie ' in u:
        return 'IE'
    if 'firefox/' in u:
        return 'Firefox'
    if 'chrome/' in u:
        return 'Chrome'
    if 'safari/' in u:
        return 'Safari'
    return '其他'


def chart_pv():
    rows = query('SELECT time_local_date, quantity FROM log_pv_2026_11 ORDER BY time_local_date')
    x = [r['time_local_date'] for r in rows]
    y = [int(r['quantity']) for r in rows]
    c = base_chart(Line, '页面浏览量 PV')
    c.add_xaxis(x)
    c.add_yaxis(
        '页面浏览量 PV', y, is_smooth=True, symbol='circle', symbol_size=6,
        linestyle_opts=opts.LineStyleOpts(width=3, color=PALETTE[0]),
        itemstyle_opts=opts.ItemStyleOpts(color=PALETTE[0]),
        label_opts=opts.LabelOpts(is_show=False),
        areastyle_opts=opts.AreaStyleOpts(opacity=0.18, color=PALETTE[0]),
        markpoint_opts=opts.MarkPointOpts(
            data=[opts.MarkPointItem(type_='max', name='最高'), opts.MarkPointItem(type_='min', name='最低')],
            symbol_size=44, label_opts=opts.LabelOpts(font_size=10)),
        markline_opts=opts.MarkLineOpts(
            data=[opts.MarkLineItem(type_='average', name='日均')],
            label_opts=opts.LabelOpts(formatter='日均 {c}', font_size=11)),
    )
    c.set_global_opts(
        title_opts=title_opts('页面浏览量 PV 日走势', '数据区间：2026-11-01 至 2026-12-01（31 天） · 总 PV 94,056 次 · 最高 2026-11-09 7,748 次'),
        tooltip_opts=opts.TooltipOpts(trigger='axis'),
        legend_opts=opts.LegendOpts(is_show=False),
        xaxis_opts=opts.AxisOpts(type_='category', boundary_gap=False, axislabel_opts=opts.LabelOpts(rotate=35, font_size=10)),
        yaxis_opts=opts.AxisOpts(type_='value', name='PV（次）'),
        datazoom_opts=[opts.DataZoomOpts(range_start=0, range_end=100), opts.DataZoomOpts(type_='inside')],
        toolbox_opts=opts.ToolboxOpts(is_show=True, feature=opts.ToolBoxFeatureOpts(
            save_as_image=opts.ToolBoxFeatureSaveAsImageOpts(), restore=opts.ToolBoxFeatureRestoreOpts())),
    )
    return c.dump_options_with_quotes()


def _bar_chart(table, title, subtitle, color, rotate=35):
    rows = query('SELECT time_local_date, quantity FROM %s ORDER BY time_local_date' % table)
    x = [r['time_local_date'] for r in rows]
    y = [int(r['quantity']) for r in rows]
    c = base_chart(Bar, title)
    c.add_xaxis(x)
    c.add_yaxis(
        title, y, bar_max_width=26,
        itemstyle_opts=opts.ItemStyleOpts(color=color),
        label_opts=opts.LabelOpts(is_show=False),
        markpoint_opts=opts.MarkPointOpts(
            data=[opts.MarkPointItem(type_='max', name='最高'), opts.MarkPointItem(type_='min', name='最低')],
            symbol_size=44, label_opts=opts.LabelOpts(font_size=10)),
        markline_opts=opts.MarkLineOpts(
            data=[opts.MarkLineItem(type_='average', name='日均')],
            label_opts=opts.LabelOpts(formatter='日均 {c}', font_size=11)),
    )
    c.set_global_opts(
        title_opts=title_opts(title, subtitle),
        tooltip_opts=opts.TooltipOpts(trigger='axis'),
        legend_opts=opts.LegendOpts(is_show=False),
        xaxis_opts=opts.AxisOpts(type_='category', axislabel_opts=opts.LabelOpts(rotate=rotate, font_size=10)),
        yaxis_opts=opts.AxisOpts(type_='value', name='数量（个）'),
        datazoom_opts=[opts.DataZoomOpts(range_start=0, range_end=100), opts.DataZoomOpts(type_='inside')],
        toolbox_opts=opts.ToolboxOpts(is_show=True, feature=opts.ToolBoxFeatureOpts(
            save_as_image=opts.ToolBoxFeatureSaveAsImageOpts(), restore=opts.ToolBoxFeatureRestoreOpts())),
    )
    return c.dump_options_with_quotes()


def chart_uip():
    return _bar_chart('log_ip_2026_11', '独立 IP 数 UIP 日统计',
                      '2026-11-01 至 2026-12-01 · 全月独立 IP 共 3,815 个 · 2026-11-02 单日最高 289 个', PALETTE[3])


def chart_nip():
    return _bar_chart('log_newip_2026_11', '新增 IP 数 NIP 日统计',
                      '2026-11-01 至 2026-12-01 · 全月新增 IP 合计 3,815 个 · 与总体独立 IP 数一致', PALETTE[4])


def chart_br():
    rows = query('SELECT time_local_date, bounceRate FROM log_ip_br_2026_11 ORDER BY time_local_date')
    x = [r['time_local_date'] for r in rows]
    y = [float(r['bounceRate']) for r in rows]
    ma = []
    for i in range(len(y)):
        if i < 4:
            ma.append(None)
        else:
            ma.append(round(sum(y[i - 4:i + 1]) / 5.0, 4))
    c = base_chart(Line, '跳出率 BR')
    c.add_xaxis(x)
    c.add_yaxis(
        '每日跳出率 BR', y, is_smooth=True, symbol='circle', symbol_size=6,
        linestyle_opts=opts.LineStyleOpts(width=3, color=PALETTE[2]),
        itemstyle_opts=opts.ItemStyleOpts(color=PALETTE[2]),
        label_opts=opts.LabelOpts(is_show=False),
        areastyle_opts=opts.AreaStyleOpts(opacity=0.22, color=PALETTE[2]),
        markpoint_opts=opts.MarkPointOpts(
            data=[opts.MarkPointItem(type_='max', name='最高'), opts.MarkPointItem(type_='min', name='最低')],
            symbol_size=44, label_opts=opts.LabelOpts(font_size=10)),
        markline_opts=opts.MarkLineOpts(
            data=[opts.MarkLineItem(type_='average', name='日均')],
            label_opts=opts.LabelOpts(formatter='日均 {c}', font_size=11)),
    )
    c.add_yaxis(
        '5 日移动平均', ma, is_smooth=True, is_symbol_show=False,
        linestyle_opts=opts.LineStyleOpts(width=2, type_='dashed', color=PALETTE[0]),
        itemstyle_opts=opts.ItemStyleOpts(color=PALETTE[0]),
        label_opts=opts.LabelOpts(is_show=False),
    )
    c.set_global_opts(
        title_opts=title_opts('跳出率 BR 日走势与 5 日移动平均（复杂折线图）',
                              '2026-11-01 至 2026-12-01 · 日均值 0.0439（12-01 仅 6 次访问，跳出率 0.6667 为异常高点）'),
        tooltip_opts=opts.TooltipOpts(trigger='axis'),
        legend_opts=opts.LegendOpts(pos_top='11%', pos_left='center'),
        xaxis_opts=opts.AxisOpts(type_='category', boundary_gap=False, axislabel_opts=opts.LabelOpts(rotate=35, font_size=10)),
        yaxis_opts=opts.AxisOpts(type_='value', name='跳出率'),
        datazoom_opts=[opts.DataZoomOpts(range_start=0, range_end=100), opts.DataZoomOpts(type_='inside')],
        toolbox_opts=opts.ToolboxOpts(is_show=True, feature=opts.ToolBoxFeatureOpts(
            save_as_image=opts.ToolBoxFeatureSaveAsImageOpts(), restore=opts.ToolBoxFeatureRestoreOpts())),
    )
    return c.dump_options_with_quotes()


def chart_time():
    rows = query("""SELECT time_local_date_hour AS h, SUM(quantity) AS q
                    FROM log_time_2026_11 GROUP BY time_local_date_hour""")
    got = {str(r['h']).zfill(2): int(r['q']) for r in rows}
    hours = ['%02d' % i for i in range(24)]
    y = [got.get(h, 0) for h in hours]
    c = base_chart(Bar, '用户每小时 PV')
    c.add_xaxis(hours)
    c.add_yaxis(
        '每小时 PV', y, bar_max_width=30,
        itemstyle_opts=opts.ItemStyleOpts(color=PALETTE[1]),
        label_opts=opts.LabelOpts(is_show=False),
        markpoint_opts=opts.MarkPointOpts(
            data=[opts.MarkPointItem(type_='max', name='高峰'), opts.MarkPointItem(type_='min', name='低谷')],
            symbol_size=44, label_opts=opts.LabelOpts(font_size=10)),
        markline_opts=opts.MarkLineOpts(
            data=[opts.MarkLineItem(type_='average', name='平均值')],
            label_opts=opts.LabelOpts(formatter='均值 {c}', font_size=11)),
    )
    c.set_global_opts(
        title_opts=title_opts('用户每小时 PV 分布（Time，全月汇总）',
                              '2026-11-01 至 2026-12-01 · 访问高峰 13 时 9,060 次，其次 11 时 7,727 次、14 时 7,163 次'),
        tooltip_opts=opts.TooltipOpts(trigger='axis'),
        legend_opts=opts.LegendOpts(is_show=False),
        xaxis_opts=opts.AxisOpts(type_='category', name='小时', axislabel_opts=opts.LabelOpts(font_size=11)),
        yaxis_opts=opts.AxisOpts(type_='value', name='PV（次）'),
        toolbox_opts=opts.ToolboxOpts(is_show=True, feature=opts.ToolBoxFeatureOpts(
            save_as_image=opts.ToolBoxFeatureSaveAsImageOpts(), restore=opts.ToolBoxFeatureRestoreOpts())),
    )
    return c.dump_options_with_quotes()


def chart_source(date=None):
    if date and date != 'all':
        rows = query('SELECT referer_domain, quantity FROM log_source_2026_11 WHERE time_local_date=%s ORDER BY quantity DESC', (date,))
        scope = date
    else:
        rows = query('SELECT referer_domain, SUM(quantity) AS quantity FROM log_source_2026_11 GROUP BY referer_domain ORDER BY quantity DESC')
        scope = '2026-11 全月汇总'
    pairs = [(r['referer_domain'], int(r['quantity'])) for r in rows]
    top = pairs[:5]
    rest = sum(v for _, v in pairs[5:])
    data = top + ([('其他域名', rest)] if rest > 0 else [])
    c = base_chart(Pie, '用户来源域名')
    c.add(
        '访问次数', data, radius=['32%', '66%'], center=['42%', '56%'], rosetype='radius',
        label_opts=opts.LabelOpts(formatter='{b}\n{d}%', font_size=12),
        itemstyle_opts=opts.ItemStyleOpts(border_color='#ffffff', border_width=2),
    )
    c.set_colors(PALETTE)
    c.set_global_opts(
        title_opts=title_opts('每天来源域数量统计（Source）', '统计范围：%s · 42.mytest.edu.cn 占比约 85.5%%' % scope if scope == '2026-11 全月汇总' else '统计范围：%s' % scope),
        tooltip_opts=opts.TooltipOpts(trigger='item', formatter='{b}<br/>访问次数：{c}（{d}%）'),
        legend_opts=opts.LegendOpts(type_='scroll', orient='vertical', pos_left='78%', pos_top='18%', item_gap=14),
    )
    return c.dump_options_with_quotes()


def chart_browser():
    rows = query('SELECT time_local_date, user_agent, quantity FROM log_browser_2026_11')
    dates = sorted({r['time_local_date'] for r in rows})
    cats = ['IE', 'QQ浏览器', 'Chrome', '搜狗浏览器', 'Edge', 'LBBROWSER', 'Safari', 'Firefox', '其他']
    data = {cat: {d: 0 for d in dates} for cat in cats}
    for r in rows:
        cat = classify_browser(r['user_agent'])
        data[cat][r['time_local_date']] += int(r['quantity'])
    c = base_chart(Line, '用户访问设备（浏览器）')
    c.add_xaxis(dates)
    for i, cat in enumerate(cats):
        vals = [data[cat][d] for d in dates]
        c.add_yaxis(
            cat, vals, is_smooth=True, is_symbol_show=False,
            linestyle_opts=opts.LineStyleOpts(width=2.2, color=PALETTE[i]),
            itemstyle_opts=opts.ItemStyleOpts(color=PALETTE[i]),
            label_opts=opts.LabelOpts(is_show=False),
        )
    c.set_global_opts(
        title_opts=title_opts('每天客户端不同浏览器数量统计（复杂多系列折线图）',
                              '2026-11-01 至 2026-12-01 · 476 种 user_agent 归类为 9 类浏览器 · 合计 94,056 次访问'),
        tooltip_opts=opts.TooltipOpts(trigger='axis'),
        legend_opts=opts.LegendOpts(type_='scroll', pos_top='11%', pos_left='center'),
        xaxis_opts=opts.AxisOpts(type_='category', boundary_gap=False, axislabel_opts=opts.LabelOpts(rotate=32, font_size=10)),
        yaxis_opts=opts.AxisOpts(type_='value', name='访问次数'),
        datazoom_opts=[opts.DataZoomOpts(range_start=0, range_end=100), opts.DataZoomOpts(type_='inside')],
        toolbox_opts=opts.ToolboxOpts(is_show=True, feature=opts.ToolBoxFeatureOpts(
            save_as_image=opts.ToolBoxFeatureSaveAsImageOpts(), restore=opts.ToolBoxFeatureRestoreOpts())),
    )
    return c.dump_options_with_quotes()


def get_option(name, date=None):
    builders = {
        'pv': chart_pv, 'uip': chart_uip, 'br': chart_br, 'nip': chart_nip,
        'time': chart_time, 'source': chart_source, 'browser': chart_browser,
    }
    if name == 'source':
        return builders[name](date)
    return builders[name]()


@app.route('/')
def index():
    total_pv = int(query('SELECT SUM(quantity) AS s FROM log_pv_2026_11')[0]['s'])
    days = int(query('SELECT COUNT(*) AS c FROM log_pv_2026_11')[0]['c'])
    total_ip = int(query('SELECT SUM(quantity) AS s FROM log_newip_2026_11')[0]['s'])
    rows = query('''SELECT b.bounceRate AS br, p.quantity AS pv
                    FROM log_ip_br_2026_11 b JOIN log_pv_2026_11 p
                      ON b.time_local_date = p.time_local_date''')
    weighted_br = sum(float(r['br']) * int(r['pv']) for r in rows) / sum(int(r['pv']) for r in rows)
    stats = {
        'total_pv': '{:,}'.format(total_pv),
        'avg_pv': '{:,}'.format(round(total_pv / days)),
        'total_ip': '{:,}'.format(total_ip),
        'weighted_br': '%.2f%%' % (weighted_br * 100),
        'days': days,
    }
    return render_template('index.html', charts=CHART_LIST, stats=stats, active='home')


@app.route('/chart/<name>')
def chart_page(name):
    meta = next((c for c in CHART_LIST if c['key'] == name), None)
    if meta is None:
        return 'Chart not found', 404
    dates = []
    if name == 'source':
        dates = [r['time_local_date'] for r in query('SELECT DISTINCT time_local_date FROM log_source_2026_11 ORDER BY time_local_date')]
    option_json = get_option(name, 'all' if name == 'source' else None)
    return render_template('chart.html', charts=CHART_LIST, meta=meta, active=name, dates=dates, option_json=option_json)


@app.route('/api/option/<name>')
def api_option(name):
    try:
        opt = get_option(name, request.args.get('date'))
    except Exception as exc:
        return jsonify({'error': str(exc)}), 500
    return Response(opt, mimetype='application/json')


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
