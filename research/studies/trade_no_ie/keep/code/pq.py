import fsspec,pyarrow.parquet as pq
u='https://huggingface.co/datasets/paperswithbacktest/Forex-1Min-Price/resolve/main/data/train-2026-10.parquet'
with fsspec.open(u,block_size=2**20) as f:
    p=pq.ParquetFile(f); m=p.metadata; print(m.num_rows,m.num_row_groups,p.schema_arrow)
    for i in range(0,m.num_row_groups,max(1,m.num_row_groups//12)):
        g=m.row_group(i); print(i,g.num_rows,g.total_byte_size//10**6,[(g.column(c).path_in_schema,g.column(c).statistics.min,g.column(c).statistics.max) for c in range(2) if g.column(c).statistics])
