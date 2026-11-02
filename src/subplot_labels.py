"""为实际绘图坐标轴按阅读顺序编号，颜色条不计作子图。"""
def label_subplots(fig):
    axes=[ax for ax in fig.axes if ax.get_label() != '<colorbar>' and ax.get_visible()]
    for i,ax in enumerate(axes):
        n=i;letters=''
        while True:
            n,r=divmod(n,26);letters=chr(97+r)+letters
            if not n:break
            n-=1
        title=ax.get_title()
        ax.set_title(f'({letters}) {title}' if title else f'({letters})')
