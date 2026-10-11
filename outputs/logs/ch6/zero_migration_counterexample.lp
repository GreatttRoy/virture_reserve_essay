\ Model zero_migration_boundary
\ LP format - for model browsing. Use MPS format to capture full model detail.
\ Signature: 0xe1cfbb0ca5796b68
Minimize
  - reserve_power_normalized
Subject To
 queue_0: processing_tasks_normalized[0] + remaining_tasks_normalized[0]
   = 0.8
 queue_1: processing_tasks_normalized[1] - remaining_tasks_normalized[0]
   + remaining_tasks_normalized[1] = 0
 delivery_1: 2 processing_tasks_normalized[1] + reserve_power_normalized
   <= 0.2
 queue_2: processing_tasks_normalized[2] - remaining_tasks_normalized[1]
   + remaining_tasks_normalized[2] = 0
 delivery_2: 2 processing_tasks_normalized[2] + reserve_power_normalized
   <= 0.2
 queue_3: processing_tasks_normalized[3] - remaining_tasks_normalized[2]
   + remaining_tasks_normalized[3] = 0
 delivery_3: 2 processing_tasks_normalized[3] + reserve_power_normalized
   <= 0.2
 queue_4: processing_tasks_normalized[4] - remaining_tasks_normalized[3]
   + remaining_tasks_normalized[4] = 0
 delivery_4: 2 processing_tasks_normalized[4] + reserve_power_normalized
   <= 0.2
 queue_5: processing_tasks_normalized[5] - remaining_tasks_normalized[4]
   + remaining_tasks_normalized[5] = 0
 queue_6: processing_tasks_normalized[6] - remaining_tasks_normalized[5]
   + remaining_tasks_normalized[6] = 0
 queue_7: processing_tasks_normalized[7] - remaining_tasks_normalized[6]
   + remaining_tasks_normalized[7] = 0
 nominal_deadline: remaining_tasks_normalized[7] = 0
Bounds
 processing_tasks_normalized[0] <= 0.2
 processing_tasks_normalized[1] <= 0.2
 processing_tasks_normalized[2] <= 0.2
 processing_tasks_normalized[3] <= 0.2
 processing_tasks_normalized[4] <= 0.2
 processing_tasks_normalized[5] <= 0.2
 processing_tasks_normalized[6] <= 0.2
 processing_tasks_normalized[7] <= 0.2
 remaining_tasks_normalized[0] <= 0.8
 remaining_tasks_normalized[1] <= 0.8
 remaining_tasks_normalized[2] <= 0.8
 remaining_tasks_normalized[3] <= 0.8
 remaining_tasks_normalized[4] <= 0.8
 remaining_tasks_normalized[5] <= 0.8
 remaining_tasks_normalized[6] <= 0.8
 remaining_tasks_normalized[7] <= 0.8
 reserve_power_normalized <= 0.2
End
